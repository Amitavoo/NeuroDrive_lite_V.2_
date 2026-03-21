import cv2
import time
import random
import os
from dotenv import load_dotenv

load_dotenv()


class CameraManager:
    """
    CameraManager handles Driver and Road camera feeds.
    Includes fallback logic to simulate data if cameras are not present.
    Supports USB cameras and IP webcams (e.g., DroidCam, IP Webcam apps).
    """
    def __init__(self):
        self.driver_cap = None
        self.road_cap = None
        self.use_simulation = True
        self.road_source_url = None

        self.frame_width = 320
        self.frame_height = 240

    def _open_ip_camera(self, url):
        """Open IP camera with optimized settings for network streams."""
        cap = cv2.VideoCapture(url)
        if cap.isOpened():
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            cap.set(cv2.CAP_PROP_FPS, 30)
        return cap

    def initialize_cameras(self, driver_source=0, road_source=None):
        """Initializes the camera capture objects."""
        if road_source is None:
            road_source = os.getenv("ROAD_CAMERA_URL", "http://192.168.1.13:8080/video")

        self.road_source_url = road_source

        try:
            # Driver Camera (Laptop Webcam)
            if driver_source is not None:
                self.driver_cap = cv2.VideoCapture(driver_source, cv2.CAP_DSHOW)
                if self.driver_cap and self.driver_cap.isOpened():
                    self.driver_cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                    self.driver_cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                    self.use_simulation = False
                    print(f"[Camera] Driver camera initialized on index {driver_source}")
                else:
                    print("[Camera] Warning: Driver camera not found.")
            else:
                print("[Camera] No driver camera source provided.")

            # Road Camera (IP Webcam or secondary USB)
            if road_source is not None:
                is_ip = isinstance(road_source, str) and (road_source.startswith("http://") or road_source.startswith("https://"))

                if is_ip:
                    print(f"[Camera] Connecting to IP camera: {road_source}")
                    self.road_cap = self._open_ip_camera(road_source)
                else:
                    try:
                        idx = int(road_source)
                        self.road_cap = cv2.VideoCapture(idx, cv2.CAP_DSHOW)
                    except ValueError:
                        self.road_cap = cv2.VideoCapture(road_source)

                if self.road_cap and self.road_cap.isOpened():
                    print(f"[Camera] Road camera connected successfully")
                else:
                    print(f"[Camera] Warning: Could not connect to road camera at {road_source}")
                    self.road_cap = None
            else:
                print("[Camera] No road camera source provided.")

        except Exception as e:
            print(f"[Camera] Initialization Error: {e}")

    def get_driver_frame(self):
        """Returns the current frame from the driver camera (BGR format)."""
        try:
            if self.driver_cap and self.driver_cap.isOpened():
                ret, frame = self.driver_cap.read()
                if ret and frame is not None:
                    frame = cv2.resize(frame, (self.frame_width, self.frame_height))
                    return frame
        except Exception as e:
            print(f"[Camera] Driver frame error: {e}")
            # Release the problematic camera
            if self.driver_cap:
                self.driver_cap.release()
                self.driver_cap = None
        return None

    def get_road_frame(self):
        """Returns the current frame from the road camera (BGR format)."""
        try:
            if self.road_cap and self.road_cap.isOpened():
                ret, frame = self.road_cap.read()
                if ret and frame is not None:
                    frame = cv2.resize(frame, (self.frame_width, self.frame_height))
                    return frame
                else:
                    # Try to reconnect IP camera if frame read failed
                    if self.road_source_url and (self.road_source_url.startswith("http://") or self.road_source_url.startswith("https://")):
                        self.road_cap.release()
                        self.road_cap = self._open_ip_camera(self.road_source_url)
        except Exception as e:
            print(f"[Camera] Road frame error: {e}")
        return None

    def release_cameras(self):
        """Release all camera resources."""
        if self.driver_cap:
            self.driver_cap.release()
            print("[Camera] Driver camera released")
        if self.road_cap:
            self.road_cap.release()
            print("[Camera] Road camera released")

camera_manager = CameraManager()
