import cv2
import sys
import os
import time

# Add root to sys.path
sys.path.append(os.getcwd())

from agents.perception.road_object.vision import VisionAgent
from core.config import config

def run_vision_test():
    print("--- 🚧 NeuroDrive Lite: Vision-Only Verification ---")
    print(f"Connecting to Road Camera: {config.DROIDCAM_URL}")
    
    # Initialize Vision Agent
    vision = VisionAgent(phone_camera_url=config.DROIDCAM_URL)
    
    # Connect
    if not vision.connect_phone_camera():
        print(f"❌ Failed to connect: {vision.last_error}")
        print("Retrying with USB Camera (Index 0)...")
        vision.phone_camera_url = "0"
        if not vision.connect_phone_camera():
            print(f"❌ USB Camera also failed: {vision.last_error}")
            return

    print("✅ Connected! Press 'q' to stop the vision check.")
    
    try:
        while True:
            # Process frame
            # We pass a dict with settings like 'rotate_frame' if needed
            res = vision.process({"rotate_frame": False}, return_frame=True)
            
            frame = res.get("processed_frame")
            metrics = res.get("key_metrics", {})
            
            if frame is not None:
                # Add some overlay for the standalone test
                status = "ALIVE" if metrics.get("is_camera_alive") else "ERROR"
                dist = metrics.get("closest_object_distance", 0.0)
                hazard = "HAZARD!!越" if metrics.get("is_hazard") else "CLEAR"
                
                cv2.putText(frame, f"Status: {status}", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                cv2.putText(frame, f"Dist: {dist:.1f}m", (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
                cv2.putText(frame, f"VSight: {hazard}", (20, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255) if hazard != "CLEAR" else (0, 255, 0), 2)
                
                cv2.imshow("NeuroDrive Lite - Vision Only Check", frame)
            else:
                print(f"⚠️ Warning: Frame is None. Error: {metrics.get('last_error')}")
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
                
            time.sleep(0.01)
            
    except KeyboardInterrupt:
        print("\nStopped by user.")
    finally:
        if vision.camera_cap:
            vision.camera_cap.release()
        cv2.destroyAllWindows()
        print("--- Vision Check Ended ---")

if __name__ == "__main__":
    run_vision_test()
