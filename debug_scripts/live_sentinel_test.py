import time
import cv2
import sys
import os
from datetime import datetime

# Add root folder to sys path for imports
sys.path.append(os.getcwd())

from agents.perception.driver_state.sentinel import sentinel

def live_test(duration=10):
    print(f"\n--- Starting 10-Second Live Sentinel Test ---")
    print(f"Time: {datetime.now().strftime('%H:%M:%S')}")
    
    # Use CAP_DSHOW for faster startup on Windows
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    
    if not cap.isOpened():
        print("❌ CRITICAL: Camera 0 could not be opened.")
        return

    start_time = time.time()
    count = 0
    
    try:
        while time.time() - start_time < duration:
            ret, frame = cap.read()
            if not ret:
                print("❌ Frame capture failed.")
                break
            
            # Run sentinel processing
            # sentinel.process handles the conversion, detection and feature fusion
            results = sentinel.process({"driver_frame": frame})
            
            # Extract key metrics
            m = results.get("key_metrics", {})
            risk = results.get("risk_level", "low").upper()
            fatigue = m.get("fatigue_score", 0.0)
            ear = m.get("eye_aspect_ratio", 0.0)
            emotions = m.get("emotions", [])
            source = m.get("source", "N/A")
            
            # Display current top emotion (if any)
            primary_emotion = emotions[0]['label'] if emotions else "neutral"
            
            # Visual Interface (Showing the camera)
            display_frame = frame.copy()
            cv2.putText(display_frame, f"Fatigue: {fatigue:.2f}", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(display_frame, f"State: {primary_emotion.upper()}", (10, 60),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.imshow('NeuroDrive - Live Sentinel Test', display_frame)
            
            # Allow quit via 'q'
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
                
            count += 1
            # time.sleep(0.1) # Removed sleep for smoother video preview

    except KeyboardInterrupt:
        print("\nTest interrupted.")
    finally:
        cap.release()
        cv2.destroyAllWindows()
        print(f"\n\n--- Test Complete ---")
        print(f"Cycles processed: {count}")
        print(f"Final Fatigue Score recorded: {fatigue:.2f}")

if __name__ == "__main__":
    live_test(12) # 12 seconds to ensure a full 10s of data
