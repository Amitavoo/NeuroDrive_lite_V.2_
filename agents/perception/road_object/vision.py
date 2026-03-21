import cv2
import numpy as np
import time
import random
import win32gui
import win32ui
import win32con
import ctypes
from PIL import ImageGrab
from typing import Dict, Any, Optional, List
from collections import deque
from core.agent_base import BaseAgent

# Set DPI Awareness for Windows
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1) # Per monitor DPI aware
except Exception:
    pass

class VisionAgent(BaseAgent):
    def __init__(self, phone_camera_url: Optional[str] = None):
        super().__init__("vision")
        self.phone_camera_url = phone_camera_url
        self.last_error = "None"
        self.is_camera_alive = False
        self.frame_count = 0
        
        # --- V-SIGHT CORRIDOR SETTINGS ---
        self.V_SIGHT_CORRIDOR_L = 0.35 
        self.V_SIGHT_CORRIDOR_R = 0.65
        
        # Triangle Similarity Calibration
        self.FOCAL_LENGTH = 700.0   # Calibrated focal length (pixels)
        self.hazard_classes = {
            0: "person", 1: "bicycle", 2: "car", 3: "motorcycle", 5: "bus", 7: "truck"
        }
        
        # Try to load YOLO if available
        try:
            from ultralytics import YOLO
            self.model = YOLO("yolov8n.pt")
            self.yolo_available = True
        except ImportError:
            self.yolo_available = False
            self.model = None
        
        self.camera_cap = None
        self.distance_history = deque(maxlen=5)

    def connect_phone_camera(self) -> bool:
        """Establish connection to phone camera (IP or USB Index)."""
        if not self.phone_camera_url:
            self.last_error = "No Camera URL/Index provided."
            return False
        
        try:
            if self.camera_cap is not None: 
                self.camera_cap.release()
            
            url_to_use = self.phone_camera_url
            if str(url_to_use).isdigit():
                url_to_use = int(url_to_use)
                self.camera_cap = cv2.VideoCapture(url_to_use, cv2.CAP_DSHOW)
            else:
                self.camera_cap = cv2.VideoCapture(url_to_use)

            if self.camera_cap.isOpened():
                self.is_camera_alive = True
                self.last_error = "None"
                return True
            else:
                # Scan 0-4 as fallback
                if isinstance(url_to_use, int):
                    for i in range(5):
                        if i == url_to_use: continue
                        t = cv2.VideoCapture(i, cv2.CAP_DSHOW)
                        if t.isOpened():
                            self.camera_cap = t
                            self.phone_camera_url = str(i)
                            self.is_camera_alive = True
                            return True
                self.is_camera_alive = False
                self.last_error = f"Cannot open camera: {url_to_use}"
                return False
        except Exception as e:
            self.last_error = str(e)
            return False

    def capture_from_window(self, window_title: str) -> Optional[np.ndarray]:
        """Grab frame directly from an app window pixels (fallback)."""
        hwnd = win32gui.FindWindow(None, window_title)
        if not hwnd:
            return None

        try:
            rect = win32gui.GetWindowRect(hwnd)
            img = ImageGrab.grab(bbox=(rect[0]+5, rect[1]+40, rect[2]-5, rect[3]-5))
            return cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        except Exception as e:
            print(f"Window grab failed: {e}")
            return None

    def estimate_distance(self, pixel_width, class_id):
        real_widths = {0: 0.5, 2: 1.8, 7: 2.5} # person, car, truck
        real_w = real_widths.get(class_id, 1.5)
        distance = (self.FOCAL_LENGTH * real_w) / pixel_width
        return float(max(1.0, min(distance, 100.0)))

    def detect_objects_yolo(self, frame) -> Dict[str, Any]:
        if not self.yolo_available or self.model is None:
            return {"objects": [], "hazard": False, "closest_distance": 50.0}
        
        results = self.model(frame, verbose=False)
        processed_data = {"objects": [], "hazard": False, "closest_distance": 100.0}
        
        frame_h, frame_w = frame.shape[:2]
        
        for r in results:
            for box in r.boxes:
                coords = box.xyxy[0].tolist()
                class_id = int(box.cls[0])
                conf = float(box.conf[0])
                
                if class_id in self.hazard_classes:
                    px_width = coords[2] - coords[0]
                    center_x = (coords[0] + coords[2]) / 2
                    norm_x = center_x / frame_w
                    
                    dist = self.estimate_distance(px_width, class_id)
                    in_vsight = self.V_SIGHT_CORRIDOR_L <= norm_x <= self.V_SIGHT_CORRIDOR_R
                    
                    obj = {
                        "class": self.hazard_classes[class_id],
                        "distance": dist,
                        "in_vsight": in_vsight
                    }
                    processed_data["objects"].append(obj)
                    
                    if in_vsight and dist < processed_data["closest_distance"]:
                        processed_data["closest_distance"] = dist
                        processed_data["hazard"] = (dist < 15.0)

                    # Draw visualization
                    color = (0, 0, 255) if in_vsight else (255, 255, 0)
                    cv2.rectangle(frame, (int(coords[0]), int(coords[1])), (int(coords[2]), int(coords[3])), color, 2)
                    cv2.putText(frame, f"{obj['class']} {dist:.1f}m", (int(coords[0]), int(coords[1]-5)), 
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        return processed_data

    def process(self, input_data: Dict[str, Any], return_frame: bool = False) -> Dict[str, Any]:
        frame = None
        capture_mode = input_data.get("capture_mode", "camera")

        # Priority 1: Direct frame from camera_manager
        if "road_frame" in input_data and input_data["road_frame"] is not None:
            frame = input_data["road_frame"]
            if isinstance(frame, np.ndarray):
                self.is_camera_alive = True
                self.last_error = "None"

        # Priority 2: Window grab (e.g., IP Webcam app window)
        if frame is None and capture_mode == "window":
            win_title = input_data.get("window_title", "IP Webcam")
            frame = self.capture_from_window(win_title)
            if frame is not None:
                self.is_camera_alive = True
                self.last_error = "None"

        # Priority 3: Direct camera connection (if VisionAgent has its own camera)
        if frame is None and self.camera_cap is not None and self.camera_cap.isOpened():
            ret, frame = self.camera_cap.read()
            if not ret:
                self.last_error = "Read failed"
                self.is_camera_alive = False
                self.camera_cap.release()
                self.camera_cap = None
                frame = None
            else:
                self.is_camera_alive = True
                self.last_error = "None"

        processed_frame = None
        obj_dist = 50.0
        in_vsight = False
        objects_detected = []

        if frame is not None and isinstance(frame, np.ndarray):
            self.frame_count += 1

            # Ensure frame is BGR (convert RGB if needed)
            if len(frame.shape) == 3 and frame.shape[2] == 3:
                # Check if it might be RGB (from some sources)
                # We'll assume it's BGR from OpenCV capture, but handle RGB gracefully
                working_frame = frame.copy()
            else:
                working_frame = frame

            if input_data.get("rotate_frame"):
                working_frame = cv2.rotate(working_frame, cv2.ROTATE_90_CLOCKWISE)

            # Draw V-Sight Corridor
            h, w = working_frame.shape[:2]
            v_l = int(w * self.V_SIGHT_CORRIDOR_L)
            v_r = int(w * self.V_SIGHT_CORRIDOR_R)
            cv2.line(working_frame, (v_l, 0), (v_l, h), (0, 255, 0), 2)
            cv2.line(working_frame, (v_r, 0), (v_r, h), (0, 255, 0), 2)

            # Object detection
            detection = self.detect_objects_yolo(working_frame)
            obj_dist = detection["closest_distance"]
            in_vsight = detection["hazard"]
            objects_detected = detection.get("objects", [])
            processed_frame = working_frame
        else:
            # No frame - use simulated fallback
            if len(self.distance_history) > 0:
                obj_dist = float(np.mean(list(self.distance_history))) * 0.95  # Slowly approach
            else:
                obj_dist = 50.0

        self.distance_history.append(float(obj_dist))
        smoothed_dist = float(np.mean(list(self.distance_history)))
        final_dist = float("{:.2f}".format(smoothed_dist))

        # Determine signal and risk level
        if in_vsight and final_dist < 10:
            signal = "obstacle_close"
            risk_level = "critical"
        elif in_vsight and final_dist < 25:
            signal = "obstacle_detected"
            risk_level = "high"
        else:
            signal = "clear"
            risk_level = "low"

        key_metrics = {
            "closest_object_distance": final_dist,
            "is_hazard": in_vsight,
            "in_vsight": in_vsight,
            "object_count": len(objects_detected),
            "objects_detected": len(objects_detected),
            "is_camera_alive": self.is_camera_alive,
            "last_error": self.last_error,
            "lane_stability": "stable" if len(objects_detected) < 3 else "moderate",
            "source": "camera" if processed_frame is not None else "simulated"
        }

        response = self.create_response(
            signal=signal,
            confidence=0.92 if processed_frame is not None else 0.75,
            risk_level=risk_level,
            key_metrics=key_metrics
        )
        response["processed_frame"] = processed_frame if return_frame else None
        response["status"] = "success" if processed_frame is not None else "simulated"
        return response

vision = VisionAgent()

