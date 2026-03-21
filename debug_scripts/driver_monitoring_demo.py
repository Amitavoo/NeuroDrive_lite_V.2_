import cv2
import mediapipe as mp
import numpy as np
import time
from collections import deque
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

class EnhancedDriverMonitor:
    def __init__(self):
        # Initialize MediaPipe Tasks (Python 3.12 compatible)
        try:
            base_options = python.BaseOptions(model_asset_path='models/face_landmarker.task')
            options = vision.FaceLandmarkerOptions(
                base_options=base_options,
                running_mode=vision.RunningMode.IMAGE,
                num_faces=1,
                min_face_detection_confidence=0.5,
                min_face_presence_confidence=0.5,
                min_tracking_confidence=0.5,
                output_face_blendshapes=True
            )
            self.detector = vision.FaceLandmarker.create_from_options(options)
            print("✅ Enhanced MediaPipe initialized.")
        except Exception as e:
            print(f"❌ MediaPipe Error: {e}")
            self.detector = None

        # Landmarks
        self.LEFT_EYE = [33, 160, 158, 133, 153, 144]
        self.RIGHT_EYE = [362, 385, 387, 263, 373, 380]

        # Improved Logic Params
        self.baseline_ear = 0.3 # Initial guess, will self-calibrate
        self.ear_history = deque(maxlen=60) # Last 2 seconds at 30fps
        self.blink_count = 0
        self.microsleep_active = False
        self.eyes_closed_start_time = None
        
        # State Machine for Blinks
        self.state = "OPEN" # OPEN, CLOSING, CLOSED
        self.ms_threshold = 0.5 # 500ms for microsleep

    def calculate_ear(self, landmarks, eye_indices):
        try:
            coords = [np.array([landmarks[idx].x, landmarks[idx].y]) for idx in eye_indices]
            # Standard EAR formula
            v1 = np.linalg.norm(coords[1] - coords[5])
            v2 = np.linalg.norm(coords[2] - coords[4])
            h_dist = np.linalg.norm(coords[0] - coords[3])
            return (v1 + v2) / (2.0 * h_dist)
        except:
            return 0.3

    def run(self):
        print("Starting Enhanced Monitor... Calibrating baseline EAR...")
        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        
        while cap.isOpened():
            success, image = cap.read()
            if not success: break

            image = cv2.flip(image, 1)
            h, w, _ = image.shape
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_image)

            if self.detector:
                results = self.detector.detect(mp_image)
                if results.face_landmarks:
                    face = results.face_landmarks[0]
                    left_ear = self.calculate_ear(face, self.LEFT_EYE)
                    right_ear = self.calculate_ear(face, self.RIGHT_EYE)
                    current_ear = (left_ear + right_ear) / 2.0
                    
                    # Update baseline (auto-calibration when eyes are open)
                    if current_ear > self.baseline_ear:
                        self.baseline_ear = 0.9 * self.baseline_ear + 0.1 * current_ear
                    
                    # Threshold is relative to your baseline (75%)
                    dynamic_threshold = self.baseline_ear * 0.70
                    now = time.time()

                    # --- Blink & Microsleep Logic ---
                    if current_ear < dynamic_threshold:
                        if self.state == "OPEN":
                            self.state = "CLOSED"
                            self.eyes_closed_start_time = now
                        
                        # Check for microsleep duration
                        duration = now - self.eyes_closed_start_time
                        if duration > self.ms_threshold:
                            self.microsleep_active = True
                        else:
                            self.microsleep_active = False
                    else:
                        if self.state == "CLOSED":
                            duration = now - self.eyes_closed_start_time
                            if 0.05 < duration < self.ms_threshold:
                                self.blink_count += 1
                            self.state = "OPEN"
                            self.eyes_closed_start_time = None
                            self.microsleep_active = False

                    # Landmarks Visualization
                    for eye_idx in self.LEFT_EYE + self.RIGHT_EYE:
                        p = face[eye_idx]
                        cv2.circle(image, (int(p.x * w), int(p.y * h)), 2, (0, 255, 0), -1)

                    # UI Feed
                    cv2.rectangle(image, (0,0), (320, 180), (20,20,20), -1)
                    cv2.putText(image, f"EAR: {current_ear:.3f} (BL: {self.baseline_ear:.2f})", (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)
                    cv2.putText(image, f"Blinks: {self.blink_count}", (10, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)
                    
                    if self.microsleep_active:
                        cv2.putText(image, "!!! MICROSLEEP !!!", (10, 140), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 3)
                        # Optional: Add a sound beep here
                    elif self.state == "CLOSED":
                        cv2.putText(image, "EYES CLOSED", (10, 140), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,255), 2)
                    else:
                        cv2.putText(image, "DRIVING: ALERT", (10, 140), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)

            cv2.imshow('NeuroDrive Lite - Enhanced Monitor', image)
            if cv2.waitKey(5) & 0xFF == ord('q'): break

        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    monitor = EnhancedDriverMonitor()
    monitor.run()
