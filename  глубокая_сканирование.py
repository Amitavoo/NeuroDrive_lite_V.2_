import cv2

def scan_all_backends():
    backends = [
        ("DSHOW", cv2.CAP_DSHOW),
        ("MSMF", cv2.CAP_MSMF),
        ("ANY", cv2.CAP_ANY)
    ]
    
    for b_name, b_val in backends:
        print(f"\nScanning with backend {b_name}...")
        for i in range(5):
            cap = cv2.VideoCapture(i + b_val)
            if cap.isOpened():
                ret, frame = cap.read()
                if ret:
                    avg = frame.mean()
                    print(f"✅ Found: Index {i} | Mean: {avg:.2f} | Shape: {frame.shape}")
                else:
                    print(f"⚠️ Index {i} opened | Read Failed")
                cap.release()
            else:
                pass

if __name__ == "__main__":
    scan_all_backends()
