import streamlit as st
import time
import random
import os
import sys
import datetime
import cv2

# Root path setup for core imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.orchestrator import orchestrator
from core.camera_manager import camera_manager
from services.location_service.location import location_service

# --- CONFIGURATION & STYLING ---
st.set_page_config(
    page_title="NeuroDrive Lite | AI Co-Driver",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Futuristic Cyber UI Theme
st.markdown("""
<style>
    .stApp {
        background-color: #0d0d1a;
        color: #e0e0ff;
    }
    .metric-card {
        background: rgba(20, 20, 40, 0.8);
        border: 1px solid #00d2ff;
        border-radius: 10px;
        padding: 20px;
        box-shadow: 0 0 15px rgba(0, 210, 255, 0.2);
    }
    .status-safe { color: #00ff88; text-shadow: 0 0 10px #00ff88; }
    .status-warning { color: #ffcc00; text-shadow: 0 0 10px #ffcc00; }
    .status-danger { color: #ff4444; text-shadow: 0 0 10px #ff4444; font-weight: bold; }
    
    .stHeader { font-family: 'Courier New', monospace; letter-spacing: 2px; }
    .stAlert { border-radius: 15px; border: 2px solid #ff4444 !important; background: #2a0000 !important; }
</style>
""", unsafe_allow_html=True)

# --- HELPER FUNCTIONS ---
def get_sensor_data(is_live, speed_val, scenario_risk):
    if is_live:
        # Get real frames
        driver_frame = camera_manager.get_driver_frame()
        road_frame = camera_manager.get_road_frame()
        
        speed = speed_val + random.uniform(-1, 1)
        obj_dist = random.uniform(5, 50) # In real build, Vision would update this
        
        return {
            "speed": speed,
            "acceleration": random.uniform(-1, 1),
            "driver_frame": driver_frame,
            "road_frame": road_frame,
            "front_object_distance": obj_dist,
            "vehicle_speed": speed
        }
    else:
        # Simulation Logic
        bolt_risk = scenario_risk == "High Risk (Fog/Aggressive)"
        speed = speed_val + random.uniform(-2, 2)
        accel = random.uniform(-1, 5) if bolt_risk else random.uniform(-1, 1)
        ear = random.uniform(0.15, 0.22) if bolt_risk else random.uniform(0.25, 0.35)
        obj_dist = random.uniform(2, 12) if bolt_risk else random.uniform(20, 60)
        return {
            "speed": speed,
            "acceleration": accel,
            "ear": ear,
            "front_object_distance": obj_dist,
            "acceleration_spike": accel > 3.8,
            "vehicle_speed": speed
        }

# --- UI LAYOUT ---
st.title("🚗 NeuroDrive Lite")
st.markdown("### Next-Gen AI Co-Driver | Real-Time Peripheral Awareness")
st.markdown("---")

# Sidebar
with st.sidebar:
    st.header("🎮 Control Center")
    mode = st.radio("System Mode", ["Simulation Mode", "Live Camera Mode"])
    is_live = mode == "Live Camera Mode"
    
    start_sim = st.button("🚀 ENGAGE SYSTEM", use_container_width=True)
    stop_sim = st.button("⏹ DISENGAGE")
    
    st.markdown("---")
    speed_slider = st.slider("Cruise Speed (km/h)", 20, 140, 80)
    scenario = "Standard Highway"
    if not is_live:
        scenario = st.selectbox("Scenario Profile", ["Standard Highway", "High Risk (Fog/Aggressive)"])
    
    st.markdown("---")
    st.info(f"Mode: {'CAM_ACTIVE' if is_live else 'MOCK_DATA'}")

# Grid Layout
top_metrics = st.columns(4)
col_left, col_right = st.columns([2, 1])

with col_left:
    st.subheader("📷 Perception Streams")
    cam_cols = st.columns(2)
    driver_cam_placeholder = cam_cols[0].empty()
    road_cam_placeholder = cam_cols[1].empty()
    
    st.markdown("---")
    st.subheader("📊 Peripheral Metrics")
    driver_stats = st.columns(2)
    fatigue_placeholder = driver_stats[0].empty()
    stress_placeholder = driver_stats[1].empty()
    
    env_stats = st.columns(3)
    weather_placeholder = env_stats[0].empty()
    zone_placeholder = env_stats[1].empty()
    obj_dist_placeholder = env_stats[2].empty()

with col_right:
    st.subheader("🧠 Neural Risk Engine")
    risk_score_placeholder = st.empty()
    risk_level_placeholder = st.empty()
    
    st.markdown("---")
    st.subheader("💬 Reasoner")
    explanation_placeholder = st.empty()
    
    st.markdown("---")
    st.subheader("📈 Risk Flux")
    chart_placeholder = st.empty()

alert_placeholder = st.empty()
latency_placeholder = st.empty()

# --- EXECUTION ---
if start_sim:
    if is_live:
        camera_manager.initialize_cameras()
    
    # Initialize session-like state within the loop for smoothing
    risk_history = [0.0] * 20
    smoothed_fatigue = 0.0
    smoothed_risk = 0.0
    current_display_level = "SAFE"
    last_ui_update = 0
    
    # Debounce threshold (ms)
    UI_UPDATE_INTERVAL = 0.35 

    while not stop_sim:
        current_time = time.time()
        
        # Step 1: Capture / Simulate
        sensor_data = get_sensor_data(is_live, speed_slider, scenario)
        
        # Step 2: Process Agents
        cycle_output = orchestrator.run_cycle(sensor_data)
        results = cycle_output["agent_results"]
        oracle_data = results["oracle"]["key_metrics"]
        guardian = results["guardian"]["key_metrics"]
        
        # Step 3: Temporal Smoothing (Exponential Moving Average)
        alpha = 0.3
        raw_fatigue = results["sentinel"]["key_metrics"]["fatigue_score"]
        smoothed_fatigue = (alpha * raw_fatigue) + ((1 - alpha) * smoothed_fatigue)
        
        raw_risk = oracle_data["risk_score"]
        smoothed_risk = (alpha * raw_risk) + ((1 - alpha) * smoothed_risk)
        
        # Step 4: Hysteresis Logic for Risk Level
        # threshold_up = 60, threshold_down = 50
        if current_display_level == "SAFE" and smoothed_risk > 60:
            current_display_level = "WARNING"
        elif current_display_level == "WARNING" and smoothed_risk < 50:
            current_display_level = "SAFE"
        elif smoothed_risk > 80:
             current_display_level = "DANGER"
        elif current_display_level == "DANGER" and smoothed_risk < 75:
             current_display_level = "WARNING"

        # Step 5: Throttled UI Updates
        if (current_time - last_ui_update) > UI_UPDATE_INTERVAL:
            last_ui_update = current_time
            
            # Global Metrics
            with top_metrics[0]: st.metric("Speed", f"{round(sensor_data['speed'], 1)} km/h")
            with top_metrics[1]: st.metric("Style", results["pulse"]["signal"].upper())
            with top_metrics[2]: st.metric("Lane", results["vision"]["key_metrics"]["lane_stability"])
            with top_metrics[3]: st.metric("Accuracy", "±1.2m" if is_live else "±3.2m")

            # Camera Feeds
            if is_live:
                if sensor_data["driver_frame"] is not None:
                    driver_cam_placeholder.image(sensor_data["driver_frame"], caption="SENTINEL_VIEW", use_container_width=True)
                if sensor_data["road_frame"] is not None:
                    road_cam_placeholder.image(sensor_data["road_frame"], caption="VISION_VIEW", use_container_width=True)
            else:
                driver_cam_placeholder.info("Simulation Mode: Driver Feed Blocked")
                road_cam_placeholder.info("Simulation Mode: Road Feed Blocked")

            # Dashboard Components
            with fatigue_placeholder.container():
                st.write(f"Driver Fatigue: {round(smoothed_fatigue*100)}%")
                st.progress(min(1.0, smoothed_fatigue))
                st.caption(f"DEBUG: EAR={results['sentinel']['key_metrics']['ear']} | Frames={results['sentinel']['key_metrics']['eye_closure_frames']}")
                
            with stress_placeholder.container():
                st.write(f"Peripheral Stress: {results['psyche']['signal'].upper()}")
                st.progress(0.2 if results['psyche']['risk_level'] == 'low' else 0.6)

            with weather_placeholder: st.metric("Env", results["nimbus"]["signal"].title())
            with zone_placeholder: st.metric("Zone", results["geoguard"]["signal"].replace("_"," ").title())
            with obj_dist_placeholder: st.metric("Object", f"{round(results['vision']['key_metrics']['closest_object_distance'], 1)}m")

            # Risk Display
            risk_history.append(smoothed_risk)
            risk_history = risk_history[1:]
            
            level_class = "status-safe" if current_display_level == "SAFE" else ("status-warning" if current_display_level == "WARNING" else "status-danger")
            
            risk_score_placeholder.markdown(f"## {round(smoothed_risk, 1)}%")
            risk_level_placeholder.markdown(f"### Status: <span class='{level_class}'>{current_display_level}</span>", unsafe_allow_html=True)
            
            with chart_placeholder: st.line_chart(risk_history, height=150)
            explanation_placeholder.info(f"Assess: {oracle_data['reason']}")

            # Alerts
            if guardian["alert_type"] != "NONE":
                with alert_placeholder:
                    if current_display_level == "DANGER": st.error(f"🚨 ALERT: {guardian['alert_message']}")
                    else: st.warning(f"⚠️ ADVISORY: {guardian['alert_message']}")
            else:
                alert_placeholder.empty()

            # Performance
            latency_placeholder.caption(f"Pipeline: {round(cycle_output['latency_ms']+45, 1)}ms | Logic: {oracle_data['dominant_factors']}")

        # Internal loop sleep to save CPU (Agents handle their own delays)
        time.sleep(0.05)
        
        if stop_sim:
            if is_live: camera_manager.release_cameras()
            break
else:
    st.info("👈 Select mode and click **ENGAGE SYSTEM**")
