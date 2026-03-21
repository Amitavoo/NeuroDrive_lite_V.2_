import cv2
import numpy as np

def diag():
    backends = [cv2.CAP_DSHOW, cv2.CAP_MSMF, cv2.CAP_ANY]
    b_nms = ["DSHOW", "MSMF", "ANY"]
    
    for b_idx, b_val in enumerate(backends):
        for i in range(2):
            print(f"Opening Index {i} with {b_nms[b_idx]}...")
            cap = cv2.VideoCapture(i + b_val)
            if cap.isOpened():
                # Read 15 frames to warm up
                for _ in range(15):
                    ret, f = cap.read()
                
                if ret:
                    avg = np.mean(f)
                    print(f"Found Device: {i} ({b_nms[b_idx]}) | Avg: {avg:.2f}")
                    if avg > 1:
                        cv2.imwrite(f"camera_works_{i}_{b_nms[b_idx]}.jpg", f)
                        print(f"✅ Success! Saved test frame to camera_works_{i}_{b_nms[b_idx]}.jpg")
                cap.release()

if __name__ == "__main__":
    diag()
