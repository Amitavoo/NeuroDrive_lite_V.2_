import cv2
import threading

def test_idx(idx):
    print(f"Testing Index {idx}...")
    cap = cv2.VideoCapture(idx, cv2.CAP_DSHOW)
    if cap.isOpened():
        ret, frame = cap.read()
        if ret: 
            print(f"✅ SUCCESS: Index {idx} | Mean: {frame.mean():.2f}")
        else:
            print(f"⚠️ FAILED: Index {idx} | Read failed")
        cap.release()
    else:
        print(f"❌ CLOSED: Index {idx}")

for i in range(5):
    t = threading.Thread(target=test_idx, args=(i,))
    t.start()
    t.join(timeout=3)
    if t.is_alive():
        print(f"🛑 TIMEOUT: Index {i} is hanging the system.")
