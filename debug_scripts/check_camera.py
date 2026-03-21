import cv2
import sys

def test_cameras(limit=10):
    print(f"Testing for available cameras (Indices 0 to {limit-1})...")
    found = []
    for i in range(limit):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                print(f"✅ Camera found at index {i}")
                found.append(i)
            cap.release()
        else:
            # print(f"❌ No camera at index {i}")
            pass
    
    if not found:
        print("❌ CRITICAL: No available cameras detected. Please check permissions.")
        print("Suggestion: Go to Windows Settings > Privacy > Camera and enable access for apps.")
    else:
        print(f"Summary: Available indices: {found}")

if __name__ == "__main__":
    test_cameras()
