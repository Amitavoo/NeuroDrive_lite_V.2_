import cv2
import sys

def test_camera(index, use_dshow=True):
    backend = "CAP_DSHOW" if use_dshow else "DEFAULT"
    print(f"Testing Index {index} with {backend}...")
    
    if use_dshow:
        cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)
    else:
        cap = cv2.VideoCapture(index)
    
    if not cap.isOpened():
        print(f"FAILED to open Index {index}")
        return False
        
    ret, frame = cap.read()
    if ret:
        print(f"SUCCESS: Captured from Index {index} ({backend})")
        cv2.imwrite(f"camera_test_{index}_{backend}.jpg", frame)
        cap.release()
        return True
    else:
        print(f"READ FAILED: Index {index}")
        cap.release()
        return False

# Scan indices 0-5 with and without DSHOW
for i in range(6):
    test_camera(i, use_dshow=True)
    test_camera(i, use_dshow=False)
