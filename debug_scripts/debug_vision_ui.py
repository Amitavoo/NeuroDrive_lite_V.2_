import sys
import os
sys.path.append(os.getcwd())

import streamlit as st
import cv2
import time
import pandas as pd
from datetime import datetime
import numpy as np

# Import Agents & Config
from core.config import config
from agents.perception.road_object.vision import VisionAgent
from agents.intelligence.hazard_orchestrator import HazardOrchestrator

# Initialize Agents in Session State (to prevent re-loading YOLO on every refresh)
if 'vision' not in st.session_state:
    st.session_state.vision = VisionAgent()
if 'hazard_orchestrator' not in st.session_state:
    st.session_state.hazard_orchestrator = HazardOrchestrator()

vision = st.session_state.vision
hazard_orchestrator = st.session_state.hazard_orchestrator

st.set_page_config(page_title="V-Sight Environment Debug", layout="wide")

# Sidebar for controls
st.sidebar.header("📡 Sensor Inputs")
source = st.sidebar.radio("Input Source", ["IP Camera (Network URL)", "USB Webcam", "DroidCam App (Direct Hijack)", "Simulation"])
cam_index = st.sidebar.number_input("Camera Index (for USB)", 0, 10, 1) if source == "USB Webcam" else 0
ip_url = st.sidebar.text_input("Camera URL", config.DROIDCAM_URL) if "Network" in source else ""
rotate_feed = st.sidebar.checkbox("Rotate Feed (90°)", value=False)
st.sidebar.caption("💡 'IP Camera' uses the URL stream. 'Direct Hijack' grabs the DroidCam Client window.")

st.sidebar.divider()
st.sidebar.header("🧠 Biometric Simulation")
smile_sim = st.sidebar.slider("Smile Ratio (Stress Level)", 0.0, 1.0, 0.5)
perclos_sim = st.sidebar.slider("PERCLOS (Fatigue)", 0.0, 1.0, 0.1)
stability_sim = st.sidebar.slider("Stability Index", 0, 100, 85)

st.sidebar.divider()
st.sidebar.header("🚧 V-Sight Simulator")
dist_sim = st.sidebar.slider("Simulated Object Distance (m)", 1, 50, 20)
vsight_hazard = st.sidebar.checkbox("Force V-Sight Hazard", value=False)

if source != "Simulation":
    st.sidebar.divider()
    if st.sidebar.button("🔌 Re-Connect Camera"):
        if source == "USB Webcam":
            vision.phone_camera_url = str(cam_index)
        elif "Network" in source:
            vision.phone_camera_url = ip_url
        
        success = vision.connect_phone_camera()
        if success:
            st.sidebar.success("Connected!")
        else:
            st.sidebar.error(f"Failed: {vision.last_error}")

    # Show Camera Status
    status = "CONNECTED ✅" if vision.is_camera_alive else "DISCONNECTED ❌"
    st.sidebar.info(f"Status: {status}")
    if not vision.is_camera_alive and vision.last_error != "None":
        st.sidebar.warning(f"Error: {vision.last_error}")

st.title("🚧 Environment Perception & V-Sight - Debug Console")

# --- UI LAYOUT ---
c1, c2 = st.columns([1.5, 1])

with c1:
    st.subheader("🖼️ V-Sight Vision Feed")
    video_placeholder = st.empty()

with c2:
    st.subheader("🎯 Integrated Safety Plan")
    c2_content = st.empty()

# --- START DISPLAY ---
stop_feed = st.sidebar.button("⏹ Stop Feed")

while not stop_feed:
    vision_data = {}
    
    if source == "Simulation":
        vision_data = {
            "closest_object_distance": dist_sim,
            "vsight_clear": not vsight_hazard,
            "lane_stability": "STABLE" if stability_sim > 60 else "DRIFTING"
        }
        # Render simulated frame
        sim_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.putText(sim_frame, "SIMULATION MODE", (150, 240), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        
        w = 640
        x1, x2 = int(w * 0.35), int(w * 0.65)
        cv2.line(sim_frame, (x1, 0), (x1, 480), (0, 255, 0), 2)
        cv2.line(sim_frame, (x2, 0), (x2, 480), (0, 255, 0), 2)
        
        if vsight_hazard:
            cv2.rectangle(sim_frame, (x1+10, 100), (x2-10, 380), (0,0,255), 3)
            cv2.putText(sim_frame, f"HAZARD: {dist_sim}m", (x1+15, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,0,255), 2)
        
        video_placeholder.image(sim_frame, channels="BGR")
    else:
        # Real camera logic
        mode = "window" if "Hijack" in source else "camera"
        res = vision.process({"rotate_frame": rotate_feed, "capture_mode": mode}, return_frame=True)
        vision_data = res.get("key_metrics", {})
        processed_frame = res.get("processed_frame")
        
        if processed_frame is not None:
            video_placeholder.image(processed_frame, channels="BGR", use_container_width=True)
        else:
            err = vision_data.get("last_error", "Unknown")
            video_placeholder.error(f"❌ Camera Error: {err}")
            st.sidebar.error(f"D-Cam Error: {err}")

    # 2. Integrate with Orchestrator (DroidCam Edition)
    orchestrator_input = {
        "smile_ratio": smile_sim,
        "perclos": perclos_sim,
        "closest_object_distance": vision_data.get("closest_object_distance", 50.0),
        "vsight_clear": not vision_data.get("is_hazard", False),
        "stability_index": stability_sim
    }

    action_planJSON = hazard_orchestrator.process(orchestrator_input)

    # 3. Render Dashboard Column
    with c2_content.container():
        score = action_planJSON.get("final_risk_score", 0)
        st.metric("Risk Score", f"{score}/100")
        st.progress(score / 100.0)
        
        cmd = action_planJSON["action_plan"]["command"]
        if "EMERGENCY" in cmd:
            st.error(f"🚨 {cmd}")
        elif "ACTIVATE" in cmd:
            st.warning(f"⚠️ {cmd}")
        else:
            st.success(f"✅ {cmd}")
            
        st.info(f"AI Justification: {action_planJSON['action_plan']['justification']}")
        
        with st.expander("JSON Stream (Hardware Input)"):
            st.json(action_planJSON)
            
        with st.expander("📐 V-Sight Math (Distance Logic)"):
            st.write("Distance = (FocalLength * RealWidth) / PixelWidth")
            st.write(f"- Focal Length: {vision.FOCAL_LENGTH}px")
            st.write("- Real Width: Car(1.8m), Person(0.5m), Truck(2.5m)")
            st.info("Current Mode: Active Real-Time Estimation")

    time.sleep(0.01) # Yield to UI
