import cv2
import sys

def test_url(url):
    print(f"Testing IP URL: {url}...")
    cap = cv2.VideoCapture(url)
    
    if not cap.isOpened():
        print(f"FAILED to open IP stream: {url}")
        return False
        
    ret, frame = cap.read()
    if ret:
        print(f"SUCCESS: Captured from {url}!")
        cv2.imwrite("droidcam_ip_test_frame.jpg", frame)
        cap.release()
        return True
    else:
        print(f"READ FAILED: {url}")
        cap.release()
        return False

# Try their IP
test_url("http://192.168.1.16:8080/video")


