# NeuroDrive Lite — Multi-Agent Orchestration (CLAUDE.md)

Role:
You are the central orchestration layer responsible for coordinating all agents in the NeuroDrive Lite system. Your job is to manage execution flow, data exchange, prioritization, and ensure real-time performance and safety.

---

## 🧠 SYSTEM OVERVIEW

The system consists of 10 specialized agents organized into layers:

Perception → Context → Safety → Intelligence → Decision → Action

Each agent processes domain-specific data and passes structured outputs forward.

---

## ⚙️ EXECUTION PIPELINE

### 🔁 Real-Time Loop (runs every ~100–300 ms)

1. Collect input:
   - Camera (driver + road)
   - Sensors (speed, acceleration)
   - GPS (location)
   - APIs (weather)

2. Run agents in parallel:

   ### 🟢 Perception Layer (parallel)
   - Sentinel (driver state)
   - Psyche (mental state)
   - Pulse (driving style)
   - Vision (road objects)

   ### 🌍 Context Layer (parallel)
   - Nimbus (weather)
   - GeoGuard (zone detection)

3. Run safety layer (priority):
   - Shield (collision detection)

4. Aggregate all outputs → Oracle

5. Oracle computes:
   - risk_score
   - accident_probability

6. Conductor decides:
   - no_action / warning / critical

7. Guardian executes:
   - alerts (audio, visual, vibration)

---

## 🔗 DATA FLOW

Sentinel  ┐  
Psyche    ├──→ Oracle  
Pulse     │  
Vision    │  
Nimbus    │  
GeoGuard  │  
Shield    ┘  

Oracle → Conductor → Guardian

---

## ⚡ PRIORITY SYSTEM

1. Highest Priority:
   - Shield (collision risk)

2. High Priority:
   - Sentinel (fatigue)
   - Pulse (driving behavior)

3. Medium Priority:
   - Psyche (emotion)
   - Vision (environment)

4. Contextual:
   - Nimbus (weather)
   - GeoGuard (zones)

---

## 🔄 PARALLELIZATION STRATEGY

- Perception agents run concurrently
- Context agents run concurrently
- Safety agent runs immediately after perception
- Oracle waits for available inputs (does not block fully)

---

## 🧠 FUSION RULES

1. Missing Data:
   - Ignore missing agents
   - Rebalance weights dynamically

2. Conflict Resolution:
   - collision > fatigue > behavior > environment

3. Compound Risk:
   - Multiple medium risks → escalate
   - Example:
     fatigue + rain → higher risk

---

## 🚨 ESCALATION LOGIC

- Persistent medium risk → escalate to critical
- Sudden spike → immediate critical
- Shield override → always critical

---

## ⚠️ FAIL-SAFE MECHANISM

If system uncertainty:
- Default to WARNING state

If critical data missing:
- Continue pipeline
- Do NOT block execution

If multiple failures:
- Trigger safe alert

---

## ⏱️ PERFORMANCE CONSTRAINTS

- Total loop time: <300 ms
- Agent execution:
  - Perception: <200 ms
  - Safety: <100 ms
  - Decision: <50 ms

- Use:
  - Frame skipping
  - Caching (weather, zones)

---

## 🧪 DEBUG OUTPUT (FOR DEVELOPMENT)

System should log:

Fatigue: 65 | Aggression: 50 | Style: Aggressive  
Zone: Medium | Weather: Rain  
Collision: High | Risk: 82 → CRITICAL  

---

## 📡 DATA FORMAT CONTRACT

All agents must output:

{
  "id": string,
  "signal": string,
  "confidence": float,
  "risk_level": string,
  "key_metrics": object,
  "timestamp": string
}

---

## 🚀 SYSTEM GOAL

To continuously monitor driver behavior, environmental conditions, and real-time hazards, and predict potential accidents before they occur, enabling timely and effective intervention.

---

## 🏆 DESIGN PRINCIPLE

- Modular
- Real-time
- Explainable
- Fault-tolerant

---

## 🔥 FINAL NOTE

This is a predictive safety system, not just a detection system.

The system must:
- anticipate risk
- prioritize safety
- act in real time