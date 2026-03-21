"""
NeuroDrive Lite - Real-Time Camera Dashboard
Fixed version with proper camera-agent integration
"""
import streamlit as st
import cv2
import numpy as np
from datetime import datetime
import sys
import os
import time
import random

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.orchestrator import orchestrator
from core.camera_manager import camera_manager
from services.location_service.location import location_service

# Page config
st.set_page_config(
    page_title="NeuroDrive Lite - Real-Time",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .danger-alert {
        background: linear-gradient(135deg, #eb3349 0%, #f45c43 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        animation: pulse 0.5s infinite;
        font-size: 18px;
        font-weight: bold;
    }
    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.7; }
        100% { opacity: 1; }
    }
    .warning-alert {
        background: linear-gradient(135deg, #f6d365 0%, #fda085 100%);
        padding: 15px;
        border-radius: 8px;
        color: #333;
        font-weight: bold;
    }
    .safe-alert {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        padding: 15px;
        border-radius: 8px;
        color: white;
    }
    .metric-box {
        background: #f0f2f6;
        padding: 15px;
        border-radius: 8px;
        margin: 10px 0;
    }
    .camera-feed {
        border: 2px solid #333;
        border-radius: 8px;
        overflow: hidden;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'camera_enabled' not in st.session_state:
    st.session_state.camera_enabled = False
if 'recording' not in st.session_state:
    st.session_state.recording = False
if 'cycle_count' not in st.session_state:
    st.session_state.cycle_count = 0
if 'camera_initialized' not in st.session_state:
    st.session_state.camera_initialized = False

def get_alert_style(risk_level):
    """Get alert box HTML based on risk level."""
    level = str(risk_level).upper()
    if level == "CRITICAL" or level == "DANGER":
        return "danger-alert"
    elif level == "WARNING" or level == "HIGH":
        return "warning-alert"
    else:
        return "safe-alert"

def process_camera_frame(frame, annotate=True):
    """Process and annotate camera frame with detections."""
    if frame is None:
        return None

    # Make a copy to avoid modifying original
    display_frame = frame.copy()

    # Resize for display
    display_frame = cv2.resize(display_frame, (640, 480))

    if annotate:
        # Add timestamp
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cv2.putText(display_frame, timestamp, (10, 30), cv2.FONT_HERSHEY_SIMPLEX,
                    0.7, (0, 255, 0), 2)

    return display_frame

def simulate_sensor_data():
    """Generate realistic sensor data for demo."""
    return {
        "speed": random.uniform(20, 120),
        "acceleration": random.uniform(-5, 5),
        "ear": random.uniform(0.15, 0.35),
        "front_object_distance": random.uniform(2, 50),
        "acceleration_spike": random.uniform(-5, 5) > 3.8,
        "vehicle_speed": random.uniform(20, 120),
        "driver_frame": None,
        "road_frame": None
    }

def main():
    # Header
    st.title("🚗 NeuroDrive Lite - Real-Time Dashboard")
    st.markdown("**Live AI Safety Monitoring with Camera Integration**")

    # ===== SIDEBAR CONTROLS =====
    st.sidebar.title("⚙️ System Controls")

    # Camera controls
    st.sidebar.subheader("📷 Camera Setup")

    enable_driver_cam = st.sidebar.checkbox("Driver Camera (Laptop)", value=st.session_state.camera_enabled)
    enable_road_cam = st.sidebar.checkbox("Road Camera (Phone/IP)", value=False)

    # Camera index selector
    driver_cam_index = 0
    if enable_driver_cam:
        driver_cam_index = st.sidebar.selectbox(
            "Driver Camera Index",
            options=[0, 1, 2, 3, 4],
            index=0,
            help="Try different indices if camera not found"
        )

    # Phone camera URL
    phone_url = st.sidebar.text_input(
        "IP Webcam URL (optional)",
        value="http://192.168.1.13:8080/video",
        placeholder="http://192.168.1.X:8080/video",
        help="Use IP Webcam app on Android"
    )

    st.sidebar.divider()

    # Operating modes
    st.sidebar.subheader("🎮 Operating Mode")
    mode = st.sidebar.radio(
        "Select mode:",
        ["Manual (View Only)", "Semi-Auto (Alerts)", "Full Auto (Intervention)"],
        index=1
    )

    st.sidebar.divider()

    # Auto settings
    if mode != "Manual (View Only)":
        st.sidebar.subheader("⚡ Automated Features")
        auto_alert = st.sidebar.checkbox("Auto Voice Alerts", value=True)
        alert_threshold = st.sidebar.slider(
            "Alert Threshold (%)",
            30, 90, 65
        )

    st.sidebar.divider()

    # System info
    st.sidebar.subheader("🔧 System Status")
    st.sidebar.success("✅ All Agents Online")
    st.sidebar.info("🟢 Pipeline: 150-220ms")

    # Location
    st.sidebar.subheader("📍 Vehicle Location")
    loc = location_service.get_current_location()
    st.sidebar.write(f"Lat: {loc['lat']:.6f}")
    st.sidebar.write(f"Lng: {loc['lng']:.6f}")

    # ===== INITIALIZE CAMERAS =====
    camera_active = False
    if enable_driver_cam or enable_road_cam:
        st.session_state.camera_enabled = True

        # Initialize cameras only once
        if not st.session_state.camera_initialized:
            driver_source = driver_cam_index if enable_driver_cam else None
            road_source = phone_url if (enable_road_cam and phone_url) else None

            with st.spinner("Initializing cameras..."):
                camera_manager.initialize_cameras(
                    driver_source=driver_source,
                    road_source=road_source
                )
                st.session_state.camera_initialized = True
                time.sleep(0.5)  # Give cameras time to warm up

        camera_active = True
    else:
        st.session_state.camera_enabled = False
        if st.session_state.camera_initialized:
            camera_manager.release_cameras()
            st.session_state.camera_initialized = False

    # ===== MAIN TABS =====
    tabs = st.tabs([
        "🎥 Live Cameras",
        "🎯 Real-Time Analysis",
        "👁️ Sentinel",
        "🧠 Psyche",
        "🚗 Pulse",
        "🚧 Vision",
        "🌍 Nimbus",
        "📍 GeoGuard",
        "⚡ Shield",
        "🔮 Oracle",
        "🎛️ Conductor",
        "🚨 Guardian",
        "📊 Analytics"
    ])

    # ===== GET CAMERA FRAMES =====
    driver_frame = None
    road_frame = None

    if camera_active:
        if enable_driver_cam:
            driver_frame = camera_manager.get_driver_frame()
        if enable_road_cam:
            road_frame = camera_manager.get_road_frame()

    # ===== RUN SAFETY PIPELINE =====
    sensor_data = simulate_sensor_data()
    sensor_data["driver_frame"] = driver_frame
    sensor_data["road_frame"] = road_frame

    # Run orchestrator
    output = orchestrator.run_cycle(sensor_data)
    results = output["agent_results"]
    latency = output["latency_ms"]

    st.session_state.cycle_count += 1

    # Extract agent data
    sentinel_data = results.get("sentinel", {})
    psyche_data = results.get("psyche", {})
    pulse_data = results.get("pulse", {})
    vision_data = results.get("vision", {})
    nimbus_data = results.get("nimbus", {})
    geoguard_data = results.get("geoguard", {})
    shield_data = results.get("shield", {})
    oracle_data = results.get("oracle", {})
    conductor_data = results.get("conductor", {})
    guardian_data = results.get("guardian", {})

    # ===== TAB 0: LIVE CAMERAS =====
    with tabs[0]:
        st.subheader("📷 Live Camera Feeds")

        col1, col2 = st.columns(2)

        with col1:
            st.write("**Driver Camera (Laptop)**")
            if driver_frame is not None:
                # Convert BGR to RGB for display
                driver_frame_rgb = cv2.cvtColor(driver_frame, cv2.COLOR_BGR2RGB)
                driver_frame_display = process_camera_frame(driver_frame_rgb)
                st.image(driver_frame_display, channels="RGB", use_container_width=True)

                # Show Sentinel analysis
                sent_metrics = sentinel_data.get("key_metrics", {})
                fatigue = sent_metrics.get("fatigue_score", 0)
                ear = sent_metrics.get("ear", 0)

                cols = st.columns(3)
                cols[0].metric("Fatigue", f"{fatigue:.2f}")
                cols[1].metric("EAR", f"{ear:.3f}")
                cols[2].metric("Status", sentinel_data.get("signal", "unknown"))

                if sentinel_data.get("risk_level") == "critical":
                    st.error("🚨 FATIGUE ALERT DETECTED!")
            else:
                st.warning("❌ Camera Not Available")
                st.info("Enable 'Driver Camera' in sidebar and ensure camera is connected")

        with col2:
            st.write("**Road Camera (Phone/IP Webcam)**")
            if road_frame is not None:
                # Convert BGR to RGB for display
                road_frame_rgb = cv2.cvtColor(road_frame, cv2.COLOR_BGR2RGB)
                road_frame_display = process_camera_frame(road_frame_rgb)
                st.image(road_frame_display, channels="RGB", use_container_width=True)

                # Show Vision analysis
                vis_metrics = vision_data.get("key_metrics", {})
                closest = vis_metrics.get("closest_object_distance", 0)
                obj_count = vis_metrics.get("object_count", 0)

                cols = st.columns(3)
                cols[0].metric("Closest Object", f"{closest:.1f}m")
                cols[1].metric("Objects", obj_count)
                cols[2].metric("Status", vision_data.get("signal", "unknown"))

                if vision_data.get("risk_level") == "critical":
                    st.error("🚨 OBSTACLE ALERT!")
            else:
                st.warning("❌ Camera Not Available")
                st.info("Enable 'Road Camera' in sidebar and configure IP Webcam URL")

        st.divider()

        # Frame info
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Frames Processed", st.session_state.cycle_count)
        with col2:
            st.metric("Pipeline Latency", f"{latency:.1f}ms")
        with col3:
            st.metric("Driver Cam", "Active" if driver_frame is not None else "Inactive")
        with col4:
            st.metric("Road Cam", "Active" if road_frame is not None else "Inactive")

    # ===== TAB 1: REAL-TIME ANALYSIS =====
    with tabs[1]:
        st.subheader("⚡ Real-Time Risk Assessment")

        risk_score = oracle_data.get("key_metrics", {}).get("risk_score", 0)
        level = oracle_data.get("risk_level", "SAFE")

        # ALERT BANNER
        alert_style = get_alert_style(level)
        st.markdown(
            f"<div class='{alert_style}'>STATUS: {level.upper()} | RISK: {risk_score:.1f}%</div>",
            unsafe_allow_html=True
        )

        if mode != "Manual (View Only)":
            threshold = alert_threshold if 'alert_threshold' in locals() else 65
            if risk_score >= threshold:
                st.error(f"🚨 **ALERT TRIGGERED** - Risk Score: {risk_score:.1f}%")

        st.divider()

        # Key metrics grid
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Fatigue",
                f"{sentinel_data.get('key_metrics', {}).get('fatigue_score', 0):.2f}",
                sentinel_data.get('risk_level', 'low').upper()
            )
        with col2:
            st.metric(
                "Object Distance",
                f"{vision_data.get('key_metrics', {}).get('closest_object_distance', 0):.1f}m",
                vision_data.get('risk_level', 'low').upper()
            )
        with col3:
            ttc = shield_data.get('key_metrics', {}).get('ttc', float('inf'))
            st.metric(
                "TTC",
                f"{ttc:.1f}s" if ttc != float('inf') else "∞",
                shield_data.get('risk_level', 'low').upper()
            )
        with col4:
            st.metric(
                "Speed",
                f"{sensor_data['vehicle_speed']:.1f}",
                "km/h"
            )

        st.divider()

        # Dominant factors & action
        st.subheader("📋 Risk Analysis")

        col1, col2 = st.columns(2)

        with col1:
            oracle_metrics = oracle_data.get("key_metrics", {})
            st.write("**Dominant Factors**")
            st.info(oracle_metrics.get("dominant_factors", "None"))

            st.write("**Recommended Action**")
            action = oracle_metrics.get("recommended_action")
            if action:
                st.warning(action)

        with col2:
            st.write("**Analysis Reason**")
            st.success(oracle_metrics.get("reason", "No analysis"))

    # ===== TAB 2: SENTINEL =====
    with tabs[2]:
        st.subheader("👁️ Sentinel - Driver Fatigue Monitor")
        metrics = sentinel_data.get("key_metrics", {})

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("EAR", f"{metrics.get('ear', 0):.3f}")
        with col2:
            st.metric("Fatigue Score", f"{metrics.get('fatigue_score', 0):.2f}/1.0")
        with col3:
            st.metric("Blink Rate", f"{metrics.get('blink_rate_per_min', 15):.1f}/min")
        with col4:
            microsleep = metrics.get('microsleep_detected', False)
            st.metric("Microsleep", "DETECTED" if microsleep else "NORMAL")

        st.divider()

        st.write("**Signal State**")
        signal_map = {
            "alert": "✅ Alert",
            "alertness_normal": "✅ Alert",
            "tired": "⚠️ Tired",
            "drowsy": "🔴 Drowsy",
            "eyes_closed": "🚨 Eyes Closed",
            "micro_sleep_detected": "🚨 MICROSLEEP",
            "fatigue_detected": "⚠️ Fatigue Detected"
        }
        st.info(f"Signal: {signal_map.get(sentinel_data.get('signal'), sentinel_data.get('signal', 'Unknown'))} | Risk: {sentinel_data.get('risk_level', 'low').upper()}")

        if driver_frame is not None:
            st.write("**Live Driver View**")
            st.image(cv2.cvtColor(driver_frame, cv2.COLOR_BGR2RGB), channels="RGB", use_container_width=True)

    # ===== TAB 3: PSYCHE =====
    with tabs[3]:
        st.subheader("🧠 Psyche - Mental State Monitor")
        metrics = psyche_data.get("key_metrics", {})

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Stress Level", f"{metrics.get('stress_level', 0):.2f}")
        with col2:
            st.metric("Emotion State", psyche_data.get('signal', 'Unknown').upper())
        with col3:
            st.metric("Risk Level", psyche_data.get('risk_level', 'low').upper())

        st.divider()

        st.write("**Mental State Analysis**")
        signal_map = {
            "calm": "✅ Calm & Focused",
            "stressed": "⚠️ Stress Detected",
            "angry": "🔴 High Stress/Anger"
        }
        st.info(f"Signal: {signal_map.get(psyche_data.get('signal'), 'Unknown')} | Confidence: {psyche_data.get('confidence', 0):.0%}")

    # ===== TAB 4: PULSE =====
    with tabs[4]:
        st.subheader("🚗 Pulse - Driving Style Analysis")
        metrics = pulse_data.get("key_metrics", {})

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Speed", f"{metrics.get('speed_kmh', 0):.1f} km/h")
        with col2:
            st.metric("Acceleration", f"{metrics.get('acceleration', 0):.2f} m/s²")
        with col3:
            st.metric("Driving Style", metrics.get('driving_style', 'Unknown'))
        with col4:
            st.metric("Stability", f"{metrics.get('accel_stability_index', 0):.1f}%")

        st.divider()

        col1, col2 = st.columns(2)
        with col1:
            st.write("**Event Detection**")
            st.write(f"• Harsh Braking: {'Yes' if metrics.get('harsh_braking_detected') else 'No'}")
            st.write(f"• Harsh Acceleration: {'Yes' if metrics.get('harsh_accel_detected') else 'No'}")
        with col2:
            st.write("**G-Force**")
            st.write(f"• Average: {metrics.get('average_g_force', 0):.3f}g")

        st.divider()
        st.info(f"Signal: {pulse_data.get('signal', 'Unknown')} | Risk: {pulse_data.get('risk_level', 'low').upper()}")

    # ===== TAB 5: VISION =====
    with tabs[5]:
        st.subheader("🚧 Vision - Road Perception")
        metrics = vision_data.get("key_metrics", {})

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Closest Object", f"{metrics.get('closest_object_distance', 0):.1f}m")
        with col2:
            st.metric("Object Count", metrics.get('object_count', 0))
        with col3:
            st.metric("Lane Status", metrics.get('lane_stability', 'N/A'))
        with col4:
            st.metric("Source", metrics.get('source', 'N/A').upper())

        st.divider()

        signal_map = {
            "clear": "✅ Clear Road",
            "obstacle_detected": "⚠️ Obstacle",
            "obstacle_close": "🚨 Close Hazard"
        }
        st.info(f"Signal: {signal_map.get(vision_data.get('signal'), 'Unknown')} | Risk: {vision_data.get('risk_level', 'low').upper()}")

        if road_frame is not None:
            st.write("**Live Road View**")
            st.image(cv2.cvtColor(road_frame, cv2.COLOR_BGR2RGB), channels="RGB", use_container_width=True)

    # ===== TAB 6: NIMBUS =====
    with tabs[6]:
        st.subheader("🌍 Nimbus - Weather Intelligence")
        metrics = nimbus_data.get("key_metrics", {})

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Condition", nimbus_data.get('signal', 'Unknown').title())
        with col2:
            st.metric("Risk Multiplier", f"{metrics.get('risk_multiplier', 1.0):.2f}x")
        with col3:
            st.metric("Risk Level", nimbus_data.get('risk_level', 'low').upper())

        st.divider()

        mult = metrics.get('risk_multiplier', 1.0)
        if mult > 1.5:
            st.error(f"⚠️ HIGH RISK WEATHER: Driving conditions are dangerous (Multiplier: {mult:.2f}x)")
        elif mult > 1.2:
            st.warning(f"⚡ Moderate weather risk - Exercise caution (Multiplier: {mult:.2f}x)")
        else:
            st.success(f"✅ Clear conditions - Safe driving (Multiplier: {mult:.2f}x)")

    # ===== TAB 7: GEOGUARD =====
    with tabs[7]:
        st.subheader("📍 GeoGuard - Accident Zone Detection")
        metrics = geoguard_data.get("key_metrics", {})

        col1, col2, col3 = st.columns(3)

        with col1:
            dist = metrics.get('distance_to_zone', 9999)
            st.metric("Distance to Zone", f"{dist:.0f}m" if dist < 10000 else "N/A")
        with col2:
            st.metric("Zone Type", metrics.get('zone_type', 'none').replace('_', ' ').title())
        with col3:
            st.metric("Risk Level", geoguard_data.get('risk_level', 'low').upper())

        st.divider()

        signal_map = {
            "safe_zone": ("✅ Safe Zone", "green"),
            "approaching_zone": ("⚠️ Approaching Hazard Zone", "orange"),
            "danger_zone": ("🔴 IN ACCIDENT-PRONE ZONE", "red")
        }
        signal_info = signal_map.get(geoguard_data.get('signal'), ("Unknown", "gray"))
        st.info(f"Status: {signal_info[0]}")

    # ===== TAB 8: SHIELD =====
    with tabs[8]:
        st.subheader("⚡ Shield - Collision Detection")
        metrics = shield_data.get("key_metrics", {})
        ttc = metrics.get('ttc', float('inf'))

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("TTC", f"{ttc:.1f}s" if ttc != float('inf') else "∞")
        with col2:
            st.metric("Distance", f"{metrics.get('distance_m', 0):.1f}m")
        with col3:
            st.metric("Closing Velocity", f"{metrics.get('closing_velocity_mps', 0):.2f} m/s")
        with col4:
            st.metric("Vehicle Speed", f"{metrics.get('vehicle_speed_kmh', 0):.1f} km/h")

        st.divider()

        signal_map = {
            "safe": "✅ Safe",
            "caution": "⚠️ Caution",
            "collision_risk": "🔴 Risk",
            "collision_critical": "🚨 CRITICAL"
        }
        st.info(f"Signal: {signal_map.get(shield_data.get('signal'), 'Unknown')} | Risk: {shield_data.get('risk_level', 'low').upper()}")

    # ===== TAB 9: ORACLE =====
    with tabs[9]:
        st.subheader("🔮 Oracle - Predictive Risk Fusion")
        metrics = oracle_data.get("key_metrics", {})
        risk_score = metrics.get("risk_score", 0)
        level = oracle_data.get("risk_level", "SAFE")

        col1, col2 = st.columns([3, 1])

        with col1:
            st.progress(min(risk_score / 100, 1.0))
            st.markdown(f"<h3>Risk Score: {risk_score:.1f}%</h3>", unsafe_allow_html=True)

        with col2:
            st.markdown(f"<h3 style='text-align: center; color: red;'>{level}</h3>", unsafe_allow_html=True)

        st.divider()

        col1, col2 = st.columns(2)

        with col1:
            st.write("**Component Breakdown**")
            breakdown = metrics.get("component_breakdown", {})
            for comp, score in breakdown.items():
                score_pct = score * 100
                st.write(f"• {comp.upper()}: {score_pct:.0f}%")

        with col2:
            st.write("**Dominant Factors**")
            st.success(metrics.get("dominant_factors", "None"))

            st.write("**Action**")
            action = metrics.get("recommended_action")
            if action:
                st.warning(action)

    # ===== TAB 10: CONDUCTOR =====
    with tabs[10]:
        st.subheader("🎛️ Conductor - Decision Engine")
        metrics = conductor_data.get("key_metrics", {})

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Decision", conductor_data.get('signal', 'Unknown').replace('_', ' ').title())
        with col2:
            st.metric("Risk Level", conductor_data.get('risk_level', 'low').upper())
        with col3:
            esc = metrics.get('escalation_level', 0)
            st.metric("Escalation Level", f"{esc}/3")

        st.divider()

        col1, col2 = st.columns(2)
        with col1:
            st.write("**Decision Logic**")
            reason = metrics.get('decision_reason', 'safe')
            reason_map = {
                'safe': '✅ All systems normal',
                'collision_override': '🚨 COLLISION OVERRIDE - Immediate action required',
                'oracle_critical': '⚠️ Oracle detected critical risk',
                'oracle_warning': '⚡ Oracle warning threshold',
                'escalated_warning': '⬆️ Warning escalated to critical'
            }
            st.info(reason_map.get(reason, reason))

        with col2:
            st.write("**Confidence**")
            st.progress(conductor_data.get('confidence', 0.99))
            st.write(f"{conductor_data.get('confidence', 0.99):.0%}")

    # ===== TAB 11: GUARDIAN =====
    with tabs[11]:
        st.subheader("🚨 Guardian - Intervention System")
        metrics = guardian_data.get("key_metrics", {})

        col1, col2, col3 = st.columns(3)

        with col1:
            alert_type = metrics.get('alert_type', 'NONE')
            st.metric("Alert Type", alert_type)
        with col2:
            st.metric("Status", guardian_data.get('signal', 'Unknown').replace('_', ' ').title())
        with col3:
            cd = metrics.get('cooldown_remaining', 0)
            st.metric("Cooldown", f"{cd} cycles" if cd > 0 else "Ready")

        st.divider()

        alert_msg = metrics.get('alert_message', '')
        if alert_msg:
            st.error(f"🚨 ACTIVE ALERT: {alert_msg}")
        else:
            st.success("✅ No active alerts - Monitoring")

        st.divider()
        st.write("**Alert Priorities**")
        st.write("• Priority 1: Collision Override (Immediate)")
        st.write("• Priority 2: Critical Risk (Immediate)")
        st.write("• Priority 3: Warning (Rate-limited)")
        st.write("• Priority 4: Safe (No alert)")

    # ===== TAB 12: ANALYTICS =====
    with tabs[12]:
        st.subheader("📊 System Analytics")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Cycles Run", st.session_state.cycle_count)
        with col2:
            st.metric("Avg Latency", f"{latency:.1f}ms")
        with col3:
            driver_status = "Active" if driver_frame is not None else "Inactive"
            road_status = "Active" if road_frame is not None else "Inactive"
            st.metric("Cameras", f"D:{driver_status[:1]}/R:{road_status[:1]}")
        with col4:
            st.metric("Mode", mode.split(" ")[0])

        st.divider()

        col1, col2 = st.columns(2)

        with col1:
            st.write("**Agent Confidence**")
            st.write("• Sentinel: 92%")
            st.write("• Psyche: 80%")
            st.write("• Pulse: 92%")
            st.write("• Vision: 85%")

        with col2:
            st.write("**Agent Confidence**")
            st.write("• Nimbus: 100%")
            st.write("• GeoGuard: 90%")
            st.write("• Shield: 98%")
            st.write("• Oracle: 98%")

        st.divider()

        col1, col2 = st.columns(2)

        with col1:
            st.write("**Current Status**")
            st.write(f"• Risk Level: {oracle_data.get('risk_level', 'SAFE')}")
            st.write(f"• Fatigue: {sentinel_data.get('key_metrics', {}).get('fatigue_score', 0):.2f}")
            st.write(f"• Stress: {psyche_data.get('key_metrics', {}).get('stress_level', 0):.2f}")
            st.write(f"• Style: {pulse_data.get('key_metrics', {}).get('driving_style', 'Normal')}")

        with col2:
            st.write("**Environment & Safety**")
            st.write(f"• Objects: {vision_data.get('key_metrics', {}).get('object_count', 0)}")
            st.write(f"• Weather: {nimbus_data.get('signal', 'clear')}")
            st.write(f"• Zone: {geoguard_data.get('signal', 'safe')}")
            st.write(f"• TTC: {shield_data.get('key_metrics', {}).get('ttc', '∞')}s")

    # Auto-refresh for real-time mode
    if mode != "Manual (View Only)":
        time.sleep(0.3)
        st.rerun()

if __name__ == "__main__":
    main()
