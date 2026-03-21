import streamlit as st
import time
import numpy as np
import sys
import os

# Add root folder to sys path for imports
sys.path.append(os.getcwd())

from agents.perception.driving_style.pulse import pulse
from agents.perception.driver_state.sentinel import sentinel
from agents.intelligence.predictive_risk.oracle import oracle

st.set_page_config(page_title="Stability Fusion Debug", layout="wide")

st.title("🧠 Multi-Agent Stability Fusion - Debug Console")
st.markdown("Test the **Volatility Filter**: How erratic behavior (Stability) compounds with Fatigue.")

if 'speed' not in st.session_state:
    st.session_state.speed = 40.0
if 'smile' not in st.session_state:
    st.session_state.smile = 0.45 # Neutral baseline
if 'last_speed' not in st.session_state:
    st.session_state.last_speed = 40.0
if 'history' not in st.session_state:
    st.session_state.history = []

# Sidebar Controls
st.sidebar.header("📊 Pulse Simulation (Driving)")
speed_slider = st.sidebar.slider("Manual Speed Adjustment", 0.0, 180.0, float(st.session_state.speed), step=0.1)

col1, col2 = st.sidebar.columns(2)
accel_trigger = col1.button("🚀 Accel Spike")
brake_trigger = col2.button("🛑 Harsh Brake")

st.sidebar.divider()
st.sidebar.header("👁️ Sentinel Simulation (Driver)")
smile_slider = st.sidebar.slider("Smile Ratio (Simulated)", 0.20, 0.80, float(st.session_state.smile), step=0.01)
st.session_state.smile = smile_slider

# Simulation Logic
current_speed = speed_slider
manual_accel = None

if accel_trigger:
    manual_accel = 8.5 # m/s^2 spike
    current_speed += 15.0
if brake_trigger:
    manual_accel = -10.0 # m/s^2 spike
    current_speed = max(0.0, current_speed - 25.0)

# 1. Process Pulse (Driving Style)
pulse_input = {"speed": current_speed}
if manual_accel is not None:
    pulse_input["acceleration"] = manual_accel
pulse_res = pulse.process(pulse_input)

# 2. Process Sentinel (Driver State)
sentinel_res = sentinel.process({"ear": 0.3, "ear_sim": True, "smile": st.session_state.smile})
# In simulation mode, we manually override the sentinel smile ratio if needed
# but since I updated sentinel.py to accept 'smile', it works.

# 3. Process Oracle (Global Fusion)
oracle_input = {
    "pulse": pulse_res,
    "sentinel": sentinel_res,
    "shield": {"risk_level": "low", "key_metrics": {"ttc": 10.0}}
}
oracle_res = oracle.process(oracle_input)

metrics = oracle_res.get("key_metrics", {})
pulse_metrics = pulse_res.get("key_metrics", {})

st.session_state.history.append({
    "time": time.time(),
    "risk": metrics.get("risk_score"),
    "stability": metrics.get("stability_index"),
    "speed": pulse_metrics.get("speed_kmh")
})

# --- UI LAYOUT ---
m1, m2, m3, m4 = st.columns(4)

# Dynamic Color for Risk
total_risk = metrics.get('risk_score', 0)
risk_color = "red" if total_risk > 75 else "orange" if total_risk > 45 else "green"

m1.metric("Final Risk Score", f"{total_risk}%", delta=None, delta_color="inverse")
m2.metric("Stability Index", f"{metrics.get('stability_index')}%")
m3.metric("Driving Style", pulse_metrics.get('driving_style'))
m4.metric("Smile Ratio", f"{st.session_state.smile:.2f}")

st.divider()

# Explainability
c1, c2 = st.columns(2)

with c1:
    st.subheader("🤖 Oracle Reasoning")
    st.markdown(f"**Signal**: `{oracle_res.get('signal')}`")
    st.info(f"**Reason**: {metrics.get('reason')}")
    
    action = metrics.get('recommended_action')
    if action:
        st.error(f"👉 **ACTION REQUIRED**: {action}")

with c2:
    st.subheader("📈 Volatility Breakdown")
    s_stab = sentinel_res.get("key_metrics", {}).get("smile_stability", 100)
    p_stab = pulse_res.get("key_metrics", {}).get("accel_stability_index", 100)
    
    st.write(f"Driver Stability (Smile): {s_stab}%")
    st.progress(s_stab / 100)
    st.write(f"Vehicle Stability (Accel): {p_stab}%")
    st.progress(p_stab / 100)

# Charts
if len(st.session_state.history) > 1:
    st.subheader("Global Risk & Stability Timeline")
    import pandas as pd
    df = pd.DataFrame(st.session_state.history).tail(50)
    st.line_chart(df.set_index('time')[['risk', 'stability']])

st.divider()
st.info("Simulation Tip: Move the speed slider rapidly to simulate acceleration, or use the buttons for predefined harsh events.")
