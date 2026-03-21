import streamlit as st
import time
import random
from datetime import datetime
import sys
import os

# Add parent to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.orchestrator import orchestrator
from services.location_service.location import location_service

# Page config
st.set_page_config(
    page_title="NeuroDrive Lite",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        margin: 10px 0;
    }
    .safe-card {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
    }
    .warning-card {
        background: linear-gradient(135deg, #f6d365 0%, #fda085 100%);
        padding: 20px;
        border-radius: 10px;
        color: #333;
    }
    .danger-card {
        background: linear-gradient(135deg, #eb3349 0%, #f45c43 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        animation: pulse 1s infinite;
    }
    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.8; }
        100% { opacity: 1; }
    }
    .agent-status {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 15px;
        background: #f0f2f6;
        border-radius: 8px;
        margin: 8px 0;
        border-left: 4px solid;
    }
    .status-low { border-left-color: #11998e; }
    .status-medium { border-left-color: #fda085; }
    .status-high { border-left-color: #f45c43; }
    .status-critical { border-left-color: #eb3349; }
</style>
""", unsafe_allow_html=True)

def get_risk_color(risk_score):
    """Determine color based on risk score."""
    if risk_score < 40:
        return "green"
    elif risk_score < 65:
        return "orange"
    else:
        return "red"

def get_risk_level_style(level):
    """Get CSS class for risk level."""
    if level == "SAFE":
        return "safe-card"
    elif level == "WARNING":
        return "warning-card"
    else:
        return "danger-card"

def simulate_sensor_data():
    """Generate mock sensor data."""
    return {
        "speed": random.uniform(20, 120),
        "acceleration": random.uniform(-5, 5),
        "ear": random.uniform(0.15, 0.35),
        "front_object_distance": random.uniform(2, 50),
        "acceleration_spike": random.uniform(-5, 5) > 3.8,
        "vehicle_speed": random.uniform(20, 120)
    }

def render_sentinel_details(sentinel_data):
    """Render Sentinel agent details."""
    st.subheader("👁️ Sentinel - Driver Fatigue Monitor")
    
    col1, col2, col3, col4 = st.columns(4)
    
    metrics = sentinel_data["key_metrics"]
    
    with col1:
        st.metric("Eye Aspect Ratio", f"{metrics['ear']:.3f}", delta="-0.01")
    with col2:
        st.metric("Fatigue Score", f"{metrics['fatigue_score']:.2f}/1.0")
    with col3:
        st.metric("Blink Rate", f"{metrics.get('blink_rate_per_min', 15):.1f}/min", delta="-2")
    with col4:
        microsleep = metrics.get('microsleep_detected', False)
        st.metric("Microsleep", "DETECTED" if microsleep else "NORMAL", 
                 delta="ALERT" if microsleep else "OK")
    
    # Signal mapping
    signal_map = {
        "alert": "✅ Alert",
        "tired": "⚠️ Tired", 
        "drowsy": "🔴 Drowsy",
        "eyes_closed": "🚨 Eyes Closed"
    }
    
    st.info(f"**Signal**: {signal_map.get(sentinel_data['signal'], sentinel_data['signal'])} | **Risk**: {sentinel_data['risk_level'].upper()}")

def render_vision_details(vision_data):
    """Render Vision agent details."""
    st.subheader("🚧 Vision - Road Perception")
    
    col1, col2, col3, col4 = st.columns(4)
    
    metrics = vision_data["key_metrics"]
    
    with col1:
        st.metric("Closest Object", f"{metrics['closest_object_distance']:.1f}m")
    with col2:
        st.metric("Object Count", metrics['object_count'])
    with col3:
        st.metric("Lane Status", metrics['lane_stability'])
    with col4:
        st.metric("Source", metrics['source'].upper())
    
    signal_map = {
        "clear": "✅ Clear Road",
        "obstacle_detected": "⚠️ Obstacle",
        "obstacle_close": "🚨 Close Hazard"
    }
    
    st.info(f"**Signal**: {signal_map.get(vision_data['signal'], vision_data['signal'])} | **Risk**: {vision_data['risk_level'].upper()}")

def render_shield_details(shield_data):
    """Render Shield agent details."""
    st.subheader("⚡ Shield - Collision Detection")
    
    col1, col2, col3, col4 = st.columns(4)
    
    metrics = shield_data["key_metrics"]
    ttc = metrics['ttc']
    
    with col1:
        st.metric("Time-To-Collision", f"{ttc}s" if ttc != float('inf') else "∞")
    with col2:
        st.metric("Distance", f"{metrics['distance_m']:.1f}m")
    with col3:
        st.metric("Closing Velocity", f"{metrics['closing_velocity_mps']:.2f} m/s")
    with col4:
        st.metric("Vehicle Speed", f"{metrics['vehicle_speed_kmh']:.1f} km/h")
    
    signal_map = {
        "safe": "✅ Safe",
        "caution": "⚠️ Caution",
        "collision_risk": "🔴 Risk",
        "collision_critical": "🚨 CRITICAL"
    }
    
    st.info(f"**Signal**: {signal_map.get(shield_data['signal'], shield_data['signal'])} | **Risk**: {shield_data['risk_level'].upper()}")

def render_oracle_fusion(oracle_data):
    """Render Oracle fusion results."""
    st.subheader("🔮 Oracle - Predictive Risk Fusion")
    
    metrics = oracle_data["key_metrics"]
    risk_score = metrics["risk_score"]
    level = oracle_data["risk_level"]
    
    # Risk gauge
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.progress(min(risk_score / 100, 1.0))
        st.markdown(f"<h2 style='color: {get_risk_color(risk_score)};'>{risk_score:.1f}%</h2>", 
                   unsafe_allow_html=True)
    
    with col2:
        status_style = get_risk_level_style(level)
        st.markdown(f"<div class='{status_style}' style='text-align: center; padding: 30px;'><h3>{level}</h3></div>", 
                   unsafe_allow_html=True)
    
    st.divider()
    
    # Component breakdown
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Component Scores**")
        breakdown = metrics.get("component_breakdown", {})
        for component, score in breakdown.items():
            score_pct = score * 100
            color = "🟢" if score < 0.4 else "🟡" if score < 0.7 else "🔴"
            st.write(f"{color} {component.upper()}: {score_pct:.0f}%")
    
    with col2:
        st.write("**Dominant Factors**")
        st.success(metrics.get("dominant_factors", "None"))
        
        st.write("\n**Recommended Action**")
        action = metrics.get("recommended_action")
        if action:
            st.warning(action)
    
    st.divider()
    
    st.write("**Analysis Reason**")
    st.info(metrics.get("reason", "No analysis available"))

def render_context_agents(results):
    """Render context agents (Nimbus, GeoGuard)."""
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🌍 Nimbus - Weather Context")
        nimbus_data = results.get("nimbus", {})
        
        weather_map = {
            "clear": "☀️ Clear",
            "rain": "🌧️ Rain",
            "fog": "🌫️ Fog",
            "snow": "❄️ Snow"
        }
        
        signal = weather_map.get(nimbus_data.get('signal'), nimbus_data.get('signal'))
        st.write(f"**Condition**: {signal}")
        st.write(f"**Risk Multiplier**: {nimbus_data.get('key_metrics', {}).get('risk_multiplier', 1.0):.1f}x")
        st.write(f"**Risk Level**: {nimbus_data.get('risk_level', 'low').upper()}")
    
    with col2:
        st.subheader("🗺️ GeoGuard - Hazard Zones")
        geoguard_data = results.get("geoguard", {})
        
        zone_map = {
            "safe_zone": "✅ Safe Zone",
            "approaching_zone": "⚠️ Approaching Hazard",
            "danger_zone": "🚨 Danger Zone"
        }
        
        signal = zone_map.get(geoguard_data.get('signal'), geoguard_data.get('signal'))
        st.write(f"**Status**: {signal}")
        st.write(f"**Zone Type**: {geoguard_data.get('key_metrics', {}).get('zone_type', 'none')}")
        st.write(f"**Distance**: {geoguard_data.get('key_metrics', {}).get('distance_to_zone', 9999):.0f}m")

def render_other_agents(results):
    """Render Psyche and Pulse agents."""
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🧠 Psyche - Mental State")
        psyche_data = results.get("psyche", {})
        
        signal_map = {
            "calm": "😊 Calm",
            "stressed": "😰 Stressed",
            "angry": "😠 Angry"
        }
        
        st.write(f"**State**: {signal_map.get(psyche_data.get('signal'), psyche_data.get('signal'))}")
        st.write(f"**Stress Level**: {psyche_data.get('key_metrics', {}).get('stress_level', 0):.2f}")
        st.write(f"**Risk**: {psyche_data.get('risk_level', 'low').upper()}")
    
    with col2:
        st.subheader("💪 Pulse - Driving Style")
        pulse_data = results.get("pulse", {})
        
        signal_map = {
            "normal": "✅ Normal",
            "unstable": "⚠️ Unstable",
            "aggressive": "🔴 Aggressive"
        }
        
        metrics = pulse_data.get("key_metrics", {})
        st.write(f"**Style**: {signal_map.get(pulse_data.get('signal'), pulse_data.get('signal'))}")
        st.write(f"**Speed**: {metrics.get('speed', 0):.1f} km/h")
        st.write(f"**Acceleration**: {metrics.get('acceleration', 0):.1f} m/s²")

def main():
    # Header
    st.title("🚗 NeuroDrive Lite")
    st.markdown("**AI-Powered Predictive Safety System for Autonomous & Semi-Autonomous Vehicles**")
    
    # Sidebar controls
    st.sidebar.title("⚙️ System Controls")
    
    auto_refresh = st.sidebar.checkbox("Auto-Refresh", value=True)
    refresh_rate = st.sidebar.slider("Refresh Rate (seconds)", 0.5, 5.0, 1.0)
    demo_cycles = st.sidebar.number_input("Demo Cycles", 1, 100, 15)
    
    st.sidebar.divider()
    
    # Location info
    st.sidebar.subheader("📍 Vehicle Location")
    loc = location_service.get_current_location()
    st.sidebar.write(f"**Latitude**: {loc['lat']:.6f}")
    st.sidebar.write(f"**Longitude**: {loc['lng']:.6f}")
    
    st.sidebar.divider()
    
    # System status
    st.sidebar.subheader("🔧 System Status")
    st.sidebar.success("✅ All Agents Online")
    st.sidebar.info("🟢 Pipeline: 150-220ms")
    
    # Main content
    tabs = st.tabs([
        "🎯 Overview",
        "👁️ Sentinel",
        "🚧 Vision",
        "⚡ Shield",
        "🔮 Oracle",
        "🌍 Context",
        "🧠 Behavior",
        "📊 Analytics"
    ])
    
    # Run orchestrator for current cycle
    sensor_data = simulate_sensor_data()
    output = orchestrator.run_cycle(sensor_data)
    results = output["agent_results"]
    latency = output["latency_ms"]
    
    # TAB 0: Overview
    with tabs[0]:
        st.subheader("Real-Time Safety Dashboard")
        
        # Main risk display
        oracle_data = results.get("oracle", {})
        risk_score = oracle_data.get("key_metrics", {}).get("risk_score", 0)
        level = oracle_data.get("risk_level", "SAFE")
        
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            st.metric("Risk Score", f"{risk_score:.1f}%", 
                     delta=f"{random.uniform(-5, 5):.1f}%")
        with col2:
            st.metric("System Latency", f"{latency:.1f}ms", 
                     delta=f"{random.uniform(-10, 10):.1f}ms")
        with col3:
            st.metric("Status", level)
        
        st.divider()
        
        # Agent status grid
        st.subheader("Agent Status")
        agent_cols = st.columns(4)
        
        agent_list = [
            ("Sentinel", results.get("sentinel", {}), "👁️"),
            ("Vision", results.get("vision", {}), "🚧"),
            ("Shield", results.get("shield", {}), "⚡"),
            ("Oracle", results.get("oracle", {}), "🔮")
        ]
        
        for idx, (name, data, emoji) in enumerate(agent_list):
            with agent_cols[idx]:
                risk = data.get("risk_level", "low").upper()
                color_map = {"LOW": "green", "MEDIUM": "orange", "HIGH": "red", "CRITICAL": "red", "SAFE": "green", "WARNING": "orange", "DANGER": "red"}
                color = color_map.get(risk, "gray")
                
                st.write(f"### {emoji} {name}")
                st.write(f"**Risk**: {risk}")
                st.write(f"**Signal**: {data.get('signal', 'N/A')}")
        
        st.divider()
        
        # Key metrics
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Fatigue & Collision")
            sentinel_metrics = results.get("sentinel", {}).get("key_metrics", {})
            shield_metrics = results.get("shield", {}).get("key_metrics", {})
            
            st.write(f"**Fatigue Score**: {sentinel_metrics.get('fatigue_score', 0):.2f}")
            st.write(f"**EAR**: {sentinel_metrics.get('ear', 0):.3f}")
            st.write(f"**TTC**: {shield_metrics.get('ttc', '∞')}s")
            st.write(f"**Distance**: {shield_metrics.get('distance_m', 0):.1f}m")
        
        with col2:
            st.subheader("Environment & Behavior")
            vision_metrics = results.get("vision", {}).get("key_metrics", {})
            pulse_metrics = results.get("pulse", {}).get("key_metrics", {})
            
            st.write(f"**Object Distance**: {vision_metrics.get('closest_object_distance', 0):.1f}m")
            st.write(f"**Lane Status**: {vision_metrics.get('lane_stability', 'N/A')}")
            st.write(f"**Vehicle Speed**: {pulse_metrics.get('speed', 0):.1f} km/h")
            st.write(f"**Acceleration**: {pulse_metrics.get('acceleration', 0):.2f} m/s²")
    
    # TAB 1: Sentinel
    with tabs[1]:
        render_sentinel_details(results.get("sentinel", {}))
    
    # TAB 2: Vision
    with tabs[2]:
        render_vision_details(results.get("vision", {}))
    
    # TAB 3: Shield
    with tabs[3]:
        render_shield_details(results.get("shield", {}))
    
    # TAB 4: Oracle
    with tabs[4]:
        render_oracle_fusion(results.get("oracle", {}))
    
    # TAB 5: Context
    with tabs[5]:
        render_context_agents(results)
    
    # TAB 6: Behavior
    with tabs[6]:
        render_other_agents(results)
    
    # TAB 7: Analytics
    with tabs[7]:
        st.subheader("System Performance Metrics")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Avg Latency", "180ms", delta="-5ms")
        with col2:
            st.metric("FPS", "5-10", delta="Stable")
        with col3:
            st.metric("Alert Rate", "45%", delta="+12%")
        with col4:
            st.metric("Uptime", "99.8%", delta="✅")
        
        st.divider()
        
        st.subheader("Risk Score History")
        
        # Generate mock history
        history_scores = [random.uniform(20, 90) for _ in range(30)]
        
        import pandas as pd
        df = pd.DataFrame({
            "Cycle": range(1, 31),
            "Risk Score": history_scores
        })
        
        st.line_chart(df.set_index("Cycle"))
        
        st.subheader("Agent Confidence Levels")
        confidence_data = {
            "Sentinel": 0.92,
            "Vision": 0.85,
            "Shield": 0.98,
            "Oracle": 0.98,
            "Psyche": 0.80,
            "Pulse": 0.95
        }
        
        conf_df = pd.DataFrame(list(confidence_data.items()), columns=["Agent", "Confidence"])
        st.bar_chart(conf_df.set_index("Agent"))

if __name__ == "__main__":
    main()
