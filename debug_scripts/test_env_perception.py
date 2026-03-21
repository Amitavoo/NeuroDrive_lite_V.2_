import sys
import os
import time

# Add root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__))))

from agents.perception.road_object.vision import vision
from agents.context.weather.nimbus import nimbus
from agents.context.accident_zone.geoguard import geoguard

def test_environment_perception():
    print("--- Environment Perception Verification ---")
    
    # 1. Test Nimbus (Weather Context)
    print("\n[1] Testing Nimbus (Weather Agent)...")
    nimbus_res = nimbus.process({})
    print(f"Signal: {nimbus_res['signal']} | Risk Multiplier: {nimbus_res['key_metrics']['risk_multiplier']}")
    
    # 2. Test GeoGuard (Accident/Hazard Zones)
    print("\n[2] Testing GeoGuard (Zone Agent)...")
    geoguard_res = geoguard.process({})
    print(f"Signal: {geoguard_res['signal']} | Distance to Zone: {geoguard_res['key_metrics']['distance_to_zone']:.1f}m")
    
    # 3. Test Vision (Road Object Detection)
    print("\n[3] Testing Vision (Perception Agent)...")
    # Simulate a run with the phone camera if URL is in .env
    from dotenv import load_dotenv
    load_dotenv()
    url = os.getenv("ROAD_CAMERA_URL")
    
    if url:
        print(f"Connecting to: {url}...")
        vision.phone_camera_url = url
        if vision.connect_phone_camera():
            print("✅ Camera connection SUCCESS.")
            res = vision.process({"capture_mode": "camera"})
            print(f"Detection Status: {res['status']}")
            print(f"Closest Object: {res['key_metrics']['closest_object_distance']}m")
            print(f"Has Hazard: {res['key_metrics']['is_hazard']}")
            vision.camera_cap.release()
        else:
            print(f"❌ Camera connection FAILED: {vision.last_error}")
    else:
        print("⚠️ No ROAD_CAMERA_URL found in .env. Skipping camera test.")

if __name__ == "__main__":
    test_environment_perception()
