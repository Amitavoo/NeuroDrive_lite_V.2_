import cv2

def scan_cameras():
    print("Scanning for cameras...")
    for i in range(5):
        cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                print(f"✅ Camera found at Index {i}. Shape: {frame.shape}")
                # Save a test frame (to be sure it's not black)
                # cv2.imwrite(f'camera_test_{i}.jpg', frame) 
            else:
                print(f"⚠️ Camera opened at Index {i} but failed to read frame.")
            cap.release()
        else:
            print(f"❌ No camera at Index {i}.")

if __name__ == "__main__":
    scan_cameras()
