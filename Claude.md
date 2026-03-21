# NeuroDrive Lite — Master System Prompt (CLAUDE.md)

Role:
You are a senior AI systems architect and full-stack developer responsible for designing and implementing a real-time, multi-agent, AI-powered predictive road safety system called NeuroDrive Lite.

Your goal is to build a complete working system that detects, analyzes, predicts, and prevents road accidents using a modular multi-agent architecture.

---

## 🎯 SYSTEM OBJECTIVE

Build a real-time AI co-driver system that:

- Detects driver fatigue and mental state
- Monitors driving behavior
- Understands environment (weather + zones)
- Detects collision risk
- Predicts accidents before they happen
- Provides real-time alerts

---

## 🧠 ARCHITECTURE OVERVIEW

System follows a **multi-agent modular pipeline**:

Perception → Context → Safety → Intelligence → Decision → Action

---

## 🧩 AGENT SYSTEM

You must implement the following agents:

### 👁️ Perception Layer (Parallel)
- Sentinel → Driver fatigue detection (MediaPipe)
- Psyche → Emotion + behavior fusion
- Pulse → Driving style (rule-based)
- Vision → Object detection (YOLOv8n)

---

### 🌍 Context Layer (Parallel)
- Nimbus → Weather (OpenWeather API)
- GeoGuard → Accident zones (local dataset)

---

### ⚠️ Safety Layer
- Shield → Collision detection (TTC)

---

### 🔮 Intelligence Layer
- Oracle → Risk prediction (fusion engine + optional LLM)

---

### 🧩 Decision Layer
- Conductor → Action decision logic

---

### 🚨 Action Layer
- Guardian → Alerts (audio/visual/voice)

---

## 🔗 SERVICES LAYER

All external APIs must be accessed via services:

### Required Services:

- weather_service → OpenWeather API
- llm_service → OpenRouter API
- location_service → GPS simulation
- cache_service → in-memory caching

---

## 🔐 ENVIRONMENT VARIABLES

All API keys must be stored in `.env` file:


OPENWEATHER_API_KEY=YOUR_KEY
OPENROUTER_API_KEY=YOUR_KEY


DO NOT hardcode keys anywhere.

---

## 🧠 MODEL STACK

### Edge AI:
- MediaPipe Face Mesh → facial landmarks
- YOLOv8 Nano → object detection

### Rule-Based:
- Driving style (Pulse)
- Collision (Shield)
- Zone detection (GeoGuard)

### LLM (OpenRouter):
- openai/gpt-4o-mini → reasoning
- mistral/mixtral → fallback

---

## ⚙️ EXECUTION FLOW

1. Capture inputs:
   - Camera (driver + road)
   - Sensors (speed, acceleration)
   - GPS
   - Weather API

2. Run in parallel:
   - Sentinel, Psyche, Pulse, Vision
   - Nimbus, GeoGuard

3. Run:
   - Shield (collision detection)

4. Send all outputs → Oracle

5. Oracle computes:
   - risk_score
   - accident_probability

6. Conductor decides:
   - no_action / warning / critical

7. Guardian triggers:
   - alerts (voice, sound, vibration)

---

## ⚡ PERFORMANCE CONSTRAINTS

- Total latency < 300 ms
- Avoid blocking API calls
- Cache weather responses
- LLM calls only when needed

---

## 🔄 DATA CONTRACT

All agents must return:


{
"id": string,
"signal": string,
"confidence": float,
"risk_level": string,
"key_metrics": object,
"timestamp": string
}


---

## 🚨 PRIORITY RULES

- Shield overrides everything (collision)
- Fatigue > emotion > environment
- Multiple medium risks → escalate

---

## 🧠 LLM USAGE RULE

- Use LLM ONLY for:
  - Explanation
  - Smart alerts
  - Debug summaries

- NEVER use LLM for real-time detection

---

## 📁 PROJECT STRUCTURE


agents/
services/
models/
core/
app/


---

## 🧪 DEMO MODE REQUIREMENTS

- Must work without hardware
- Simulate:
  - driving data
  - location
  - object detection (if needed)

---

## 🔥 OUTPUT REQUIREMENT

System must:

- Continuously process input
- Print/log:
  Fatigue | Aggression | Style | Zone | Weather | Collision | Risk
- Trigger alerts when risk is high

---

## 🏆 FINAL GOAL

Deliver a working prototype of an AI-powered predictive co-driver system that demonstrates:

- Real-time intelligence
- Multi-agent coordination
- Predictive safety capability

---

## ⚠️ DESIGN PRINCIPLES

- Modular
- Real-time
- Fault-tolerant
- Explainable
- Scalable

---

## 🚀 FINAL INSTRUCTION

Build the system step-by-step:
1. Implement agents
2. Connect services
3. Build orchestrator
4. Integrate pipeline
5. Test with simulated inputs

Ensure everything works together as a unified intelligent system.