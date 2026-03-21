import cv2
import sys

def test_camera(index):
    print(f"Testing Camera Index {index} with CAP_DSHOW...")
    cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)
    
    if not cap.isOpened():
        print(f"FAILED: Could not open Camera {index}")
        return False
        
    ret, frame = cap.read()
    if ret:
        print(f"SUCCESS: Captured frame from Camera {index}!")
        cv2.imwrite("droidcam_test_frame.jpg", frame)
        print("Frame saved as 'droidcam_test_frame.jpg'")
        cap.release()
        return True
    else:
        print(f"FAILED: Could not read frame from Camera {index}")
        cap.release()
        return False

# Scan common indices
for i in [1, 0, 2]:
    if test_camera(i):
        sys.exit(0)

sys.exit(1)
