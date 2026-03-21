import time
import cv2
from agents.perception.driver_state.sentinel import sentinel

def test():
    print("DEBUG: Checking if Sentinel has mp_face_mesh...")
    print(f"Sentinel.mp_face_mesh: {sentinel.mp_face_mesh}")
    
    # Check camera directly first
    print("DEBUG: Testing VideoCapture(0)...")
    cap = cv2.VideoCapture(0)
    isOpen = cap.isOpened()
    print(f"cap.isOpened(): {isOpen}")
    
    if isOpen:
        ret, frame = cap.read()
        print(f"cap.read() successful: {ret}")
        if ret:
            print(f"Frame shape: {frame.shape}")
        cap.release()
    else:
        print("❌ FAILED: cap.isOpened() returned False for index 0.")

    # Run one cycle
    print("\nDEBUG: Running one cycle through sentinel...")
    input_data = {}
    if isOpen:
        cap = cv2.VideoCapture(0)
        ret, frame = cap.read()
        if ret:
            input_data["driver_frame"] = frame
        cap.release()
    
    result = sentinel.process(input_data)
    print(f"Result: {result}")

if __name__ == "__main__":
    test()
