import sys
import os
import cv2
import numpy as np

# Add root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__))))

def check_yolo():
    print("--- YOLO Vision Model Check ---")
    try:
        from ultralytics import YOLO
        print("✅ Success: ultralytics is installed.")
        
        # Test loading model
        print("Loading yolov8n.pt...")
        model = YOLO("yolov8n.pt")
        print("✅ Success: Model loaded successfully.")
        
        # Dummy inference
        dummy_frame = np.zeros((640, 640, 3), dtype=np.uint8)
        results = model(dummy_frame, verbose=False)
        print("✅ Success: Dummy inference completed.")
        
        return True
    except ImportError:
        print("❌ Error: ultralytics is NOT installed (pip install ultralytics)")
        return False
    except Exception as e:
        print(f"❌ Error during model check: {e}")
        return False

if __name__ == "__main__":
    check_yolo()
