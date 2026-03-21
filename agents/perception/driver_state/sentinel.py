from typing import Dict, Any
import numpy as np
import cv2
from collections import deque
import time
from core.agent_base import BaseAgent

try:
    import mediapipe as mp
    from mediapipe.tasks import python
    from mediapipe.tasks.python import vision
    mp_tasks = True
except ImportError:
    mp_tasks = False

class SentinelAgent(BaseAgent):
    """
    Sentinel (Driver State Agent)
    Monitors fatigue using REAL-TIME Eye Aspect Ratio (EAR).
    Fixed for Python 3.12 using MediaPipe Tasks API.
    """
    def __init__(self):
        super().__init__("sentinel")
        self.fatigue_score = 0.0
        self.detector = None
        
        if mp_tasks:
            try:
                # Use FaceLandmarker for Python 3.12
                # We need a model file. If not present, we will fallback.
                # Usually users have face_landmarker.task in models/
                base_options = python.BaseOptions(model_asset_path='models/face_landmarker.task')
                options = vision.FaceLandmarkerOptions(
                    base_options=base_options,
                    running_mode=vision.RunningMode.VIDEO, # Using VIDEO mode
                    num_faces=1,
                    min_face_detection_confidence=0.1, # Super sensitive
                    min_face_presence_confidence=0.1,
                    min_tracking_confidence=0.1,
                    output_face_blendshapes=True
                )
                self.detector = vision.FaceLandmarker.create_from_options(options)
                print("[Sentinel] MediaPipe Tasks (Python 3.12) initialized successfully.")
            except Exception as e:
                print(f"[Sentinel] Task-based MediaPipe error: {e}. Falling back to logic-only.")
        else:
            print("[Sentinel] MediaPipe NOT FOUND. Running in logic-only mode.")

        # Temporal tracking
        self.HISTORY_SIZE = 90 # Define HISTORY_SIZE for ear_history
        self.ear_history = deque(maxlen=self.HISTORY_SIZE)
        self.fatigue_history = deque(maxlen=30)
        self.smile_history = deque(maxlen=30) # Volatility tracking
        self.blink_times = deque(maxlen=20)
        
        # Eye indices (standard indices for Task API)
        self.LEFT_EYE_IDX = [33, 160, 158, 133, 153, 144]
        self.RIGHT_EYE_IDX = [362, 385, 387, 263, 373, 380]
        
        # State variables
        self.closure_frames = 0
        self.eyes_closed_start = None
        self.EAR_THRESHOLD = 0.21
        self.PROLONGED_CLOSURE_SEC = 0.4

    def _calculate_ear(self, landmarks, eye_indices):
        try:
            coords = []
            for idx in eye_indices:
                lm = landmarks[idx]
                coords.append(np.array([lm.x, lm.y])) # Normalized coords
            
            v_dist1 = np.linalg.norm(coords[1] - coords[5])
            v_dist2 = np.linalg.norm(coords[2] - coords[4])
            h_dist = np.linalg.norm(coords[0] - coords[3])
            return (v_dist1 + v_dist2) / (2.0 * h_dist)
        except:
            return 0.3

    def _blink_rate_per_min(self) -> float:
        now = time.time()
        recent = [t for t in self.blink_times if (now - t) <= 60]
        if len(recent) < 2: return 15.0
        span = recent[-1] - recent[0]
        if span <= 0: return 15.0
        return (len(recent) / span) * 60.0

    def _estimate_emotions(self, face_landmarks):
        """
        Heuristic emotion estimation based on landmarks (for multimodal fusion demo).
        """
        try:
            # EAR/MAR Landmarks
            m = [13, 14, 61, 291] # 13,14=Vertical | 61,291=Horizontal (Corners)
            coords = [np.array([face_landmarks[idx].x, face_landmarks[idx].y]) for idx in m]
            v_dist = np.linalg.norm(coords[0] - coords[1])
            h_dist = np.linalg.norm(coords[2] - coords[3])
            
            # --- CALIBRATED MEASURES (Face-Relative) ---
            # Eye outer distance for normalization
            eye_outer = [33, 263] 
            e_coords = [np.array([face_landmarks[idx].x, face_landmarks[idx].y]) for idx in eye_outer]
            eye_dist = np.linalg.norm(e_coords[0] - e_coords[1])
            
            emotions = []
            
            # --- Emotion 1: Stress/Yawning (MAR) ---
            mar = v_dist / h_dist if h_dist > 0 else 0
            if mar > 0.45: 
                emotions.append({'label': 'stress', 'score': min(1.0, mar)})
            else: 
                emotions.append({'label': 'neutral', 'score': 0.8})
            
            # --- Emotion 2: Smile (Smile Size) ---
            # Use ratio of mouth width to eye distance for distance-independence
            smile_ratio = h_dist / eye_dist if eye_dist > 0 else 0
            
            # Neutral ratio is typically ~0.35-0.45. Smile is >0.55.
            if smile_ratio > 0.52:
                # Map 0.52 -> 0.0 score, 0.70 -> 1.0 score
                smile_intensity = min(1.0, max(0.0, (smile_ratio - 0.52) / 0.18))
                emotions.append({'label': 'happy', 'score': smile_intensity})
            
            # --- STABILITY INDEX (Volatility Filter) ---
            self.smile_history.append(smile_ratio)
            smile_std = np.std(list(self.smile_history)) if len(self.smile_history) >= 10 else 0.0
            # Normalize: std_dev of 0.5 drops stability to 0%
            smile_stability = max(0.0, min(100.0, 100 - (smile_std * 200)))
            
            # --- Emotion 3: Anxiety (Eyebrow distance) ---
            inner_brows = [55, 285]
            dist = np.linalg.norm(np.array([face_landmarks[55].x, face_landmarks[55].y]) - 
                                  np.array([face_landmarks[285].x, face_landmarks[285].y]))
            if dist > 0.08: 
                emotions.append({'label': 'anxious', 'score': 0.5})
            
            return emotions
        except:
            return [{'label': 'neutral', 'score': 1.0}]

    def calculate_fatigue_score(self, emotion_results, eye_metrics):
        """
        Multimodal Fusion Logic:
        Score = (0.4 * EmotionWeight) + (0.6 * EyeMetricWeight)
        """
        # 1. Emotion Weighting
        stress_map = {'angry': 0.8, 'stress': 1.0, 'anxious': 0.7, 'sad': 0.5, 'happy': -0.7, 'neutral': 0}
        emotion_score = sum([stress_map.get(e['label'], 0) * e['score'] for e in emotion_results])
        
        # 2. Eye Tracking Weighting (PERCLOS)
        eye_score = eye_metrics['perclos'] * 5.0 # Impact boost
        
        # 3. Final Compilation (Normalized 0.0 - 1.0)
        raw_score = (0.4 * emotion_score) + (0.6 * eye_score)
        fatigue_score = max(0.0, min(1.0, raw_score))
        
        return round(float(fatigue_score), 2)

    def _fatigue_score(self, ear: float, microsleep_detected: bool) -> float:
        # Legacy placeholder for compatibility
        return 0.0

    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        frame = input_data.get("driver_frame")
        # 1) Try REAL-TIME CAMERA DATA (Primary)
        if frame is not None and self.detector:
            # Convert frame to RGB (Critical for MediaPipe detection)
            # We use VIDEO mode for better temporal tracking
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
            ts_ms = int(time.time() * 1000)
            detection_result = self.detector.detect_for_video(mp_image, ts_ms)
            
            if detection_result.face_landmarks:
                face_landmarks = detection_result.face_landmarks[0]
                left_ear = self._calculate_ear(face_landmarks, self.LEFT_EYE_IDX)
                right_ear = self._calculate_ear(face_landmarks, self.RIGHT_EYE_IDX)
                raw_ear = (left_ear + right_ear) / 2.0
                current_emotions = self._estimate_emotions(face_landmarks)
                
                self.ear_history.append(raw_ear)
                smooth_ear = float(np.mean(self.ear_history))
                now = time.time()
                microsleep_detected = False
                
                if smooth_ear < self.EAR_THRESHOLD:
                    self.closure_frames += 1
                    if self.eyes_closed_start is None: self.eyes_closed_start = now
                    elif (now - self.eyes_closed_start) > self.PROLONGED_CLOSURE_SEC:
                        microsleep_detected = True
                else:
                    if self.eyes_closed_start is not None:
                        if 0.05 < (now - self.eyes_closed_start) < self.PROLONGED_CLOSURE_SEC:
                            self.blink_times.append(now)
                    self.eyes_closed_start = None
                    self.closure_frames = max(0, self.closure_frames - 2)

                num_closed = sum(1 for e in self.ear_history if e < self.EAR_THRESHOLD)
                perclos = num_closed / len(self.ear_history) if self.ear_history else 0.0
                fatigue_score = self.calculate_fatigue_score(current_emotions, {'perclos': perclos, 'blink_rate': self._blink_rate_per_min()})
                
                if microsleep_detected or fatigue_score > 0.7: signal, risk = "micro_sleep_detected", "critical"
                elif fatigue_score > 0.4: signal, risk = "fatigue_detected", "medium"
                else: signal, risk = "alertness_normal", "low"

                # Final metric extraction for reporting
                final_smile = float(smile_ratio) if 'smile_ratio' in locals() else 0.0
                final_stability = float(smile_stability) if 'smile_stability' in locals() else 100.0
                blink_rate_val = self._blink_rate_per_min()
                
                return self.create_response(
                    signal=signal,
                    confidence=0.92,
                    risk_level=risk,
                    key_metrics={
                        "fatigue_score": float(int(float(fatigue_score) * 100) / 100.0),
                        "ear": float(int(float(smooth_ear) * 1000) / 1000.0), # shorthand
                        "eye_aspect_ratio": float(int(float(smooth_ear) * 1000) / 1000.0),
                        "smile_ratio": float(int(final_smile * 1000) / 1000.0),
                        "smile_stability": float(int(final_stability * 10) / 10.0),
                        "blink_rate": float(int(float(blink_rate_val) * 10) / 10.0),
                        "blink_rate_per_min": float(int(float(blink_rate_val) * 10) / 10.0),
                        "perclos": float(int(float(perclos) * 100) / 100.0),
                        "emotions": current_emotions,
                        "microsleep_detected": microsleep_detected,
                        "source": "camera"
                    }
                )
            else:
                # Face not found - but we have a frame. Return error but with valid metrics structure
                return self.create_response(
                    signal="face_not_detected",
                    confidence=0.0,
                    risk_level="unknown",
                    key_metrics={
                        "error": "DRIVER FACE NOT FOUND",
                        "fatigue_score": 0.0,
                        "ear": 0.0,
                        "eye_aspect_ratio": 0.0,
                        "blink_rate": 0.0,
                        "blink_rate_per_min": 0.0,
                        "perclos": 0.0,
                        "emotions": [],
                        "microsleep_detected": False,
                        "source": "camera"
                    }
                )

        # 2) Fallback to simulation mode if 'ear' is provided (mostly for testing/static dashboards)
        simulated_ear = input_data.get("ear")
        if simulated_ear is not None:
            self.ear_history.append(float(simulated_ear))
            smooth_ear = float(np.mean(self.ear_history))
            now = time.time()
            microsleep_detected = False
            
            if smooth_ear < self.EAR_THRESHOLD:
                self.closure_frames += 1
                if self.eyes_closed_start is None: self.eyes_closed_start = now
                elif (now - self.eyes_closed_start) > self.PROLONGED_CLOSURE_SEC:
                    microsleep_detected = True
            else:
                if self.eyes_closed_start is not None:
                    if 0.05 < (now - self.eyes_closed_start) < self.PROLONGED_CLOSURE_SEC:
                        self.blink_times.append(now)
                self.eyes_closed_start = None
                self.closure_frames = max(0, self.closure_frames - 2)

            num_closed = sum(1 for e in self.ear_history if e < self.EAR_THRESHOLD)
            perclos = num_closed / len(self.ear_history) if self.ear_history else 0.0
            fatigue_score = self.calculate_fatigue_score([{'label': 'neutral', 'score': 1.0}], {'perclos': perclos, 'blink_rate': self._blink_rate_per_min()})
            
            if microsleep_detected or fatigue_score > 0.7: signal, risk = "micro_sleep_detected", "critical"
            elif fatigue_score > 0.4: signal, risk = "fatigue_detected", "medium"
            else: signal, risk = "alertness_normal", "low"

            return self.create_response(
                signal=signal,
                confidence=0.5,
                risk_level=risk,
                key_metrics={
                    "fatigue_score": fatigue_score,
                    "ear": round(smooth_ear, 3), # shorthand
                    "eye_aspect_ratio": round(smooth_ear, 3),
                    "smile_ratio": 0.0,
                    "smile_stability": 100.0,
                    "blink_rate": round(self._blink_rate_per_min(), 1),
                    "blink_rate_per_min": round(self._blink_rate_per_min(), 1),
                    "perclos": round(perclos, 2),
                    "emotions": [{'label': 'neutral', 'score': 1.0}],
                    "microsleep_detected": microsleep_detected,
                    "source": "simulation"
                }
            )

        # 3) Error - No camera and no simulation data
        return self.create_response(
            signal="camera_inaccessible",
            confidence=0.0,
            risk_level="unknown",
            key_metrics={
                "error": "NO REAL-TIME CAMERA DATA",
                "fatigue_score": 0.0,
                "ear": 0.0,
                "eye_aspect_ratio": 0.0,
                "smile_ratio": 0.0,
                "smile_stability": 100.0,
                "blink_rate_per_min": 0.0,
                "perclos": 0.0,
                "emotions": [],
                "microsleep_detected": False,
                "source": "none"
            }
        )

sentinel = SentinelAgent()

if __name__ == "__main__":
    import colorama
    colorama.init()
    from colorama import Fore, Style

    print(f"{Fore.CYAN}Starting Driver Sentinel - Backend Live Test{Style.RESET_ALL}")
    
    # Critical Fix for Camera Access
    print(f"{Fore.WHITE}Checking camera access on Index 0...{Style.RESET_ALL}")
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW) # Use CAP_DSHOW for faster startup on Windows
    
    if not cap.isOpened():
        print(f"{Fore.RED}❌ CAMERA ACCESS DENIED. REAL-TIME TESTING BLOCKED.{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}Falling back to Simulation Mode.{Style.RESET_ALL}")
        # The original code had has_camera = False here, but the new logic removes simulation.
        # So, if camera is not opened, the script should probably exit or handle it differently.
        # For now, we'll let the process method handle the "camera_inaccessible" error.
        # However, the test loop itself won't run without a camera.
        print(f"{Fore.RED}Exiting as camera is essential for this real-time test.{Style.RESET_ALL}")
        exit()
    else:
        print(f"{Fore.GREEN}✅ CAMERA ACCESS GRANTED.{Style.RESET_ALL}")

    try:
        print(f"{Fore.YELLOW}Launching Camera Window... (Press 'q' in window to quit){Style.RESET_ALL}")
        while True:
            ret, frame = cap.read()
            if not ret:
                print(f"\n{Fore.RED}❌ ERROR: Frame Capture Failed.{Style.RESET_ALL}")
                break
            
            # Check for black frames
            avg_brightness = np.mean(frame)
            if avg_brightness < 5:
                print(f"\r[{Fore.RED}WARNING {Style.RESET_ALL}] CAMERA IS DARK/BLACK ({avg_brightness:.1f}) | Check permissions!", end="")
            
            res = sentinel.process({"driver_frame": frame})
            
            # Show live window
            display_frame = frame.copy()
            if avg_brightness < 5:
                cv2.putText(display_frame, "!!! CAMERA BLOCKED / BLACK !!!", (50, 100),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            else:
                cv2.putText(display_frame, f"Sentinel: {res['risk_level'].upper()}", (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            cv2.imshow('NeuroDrive Lite - Driver Intelligence (Real-Time)', display_frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

            m = res.get("key_metrics", {})
            if "error" in m and avg_brightness >= 5:
                print(f"\r[{Fore.RED}ERROR   {Style.RESET_ALL}] {m['error']:30}", end="")
            elif avg_brightness >= 5:
                e = m.get('emotions', [{'label': 'N/A', 'score': 0}])[0]
                color = Fore.GREEN
                if res["risk_level"] == "critical": color = Fore.RED
                elif res["risk_level"] == "medium": color = Fore.YELLOW
                print(f"\r[{color}{res['risk_level'].upper():8}{Style.RESET_ALL}] FATIGUE: {int(m.get('fatigue_score',0)*100):3}% | EAR: {m.get('eye_aspect_ratio',0):.3f} | {e['label']}", end="")
            
    except KeyboardInterrupt:
        print(f"\n{Fore.CYAN}Test stopped.{Style.RESET_ALL}")
    finally:
        cv2.destroyAllWindows()
        cap.release()
