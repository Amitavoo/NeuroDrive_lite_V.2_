# NeuroDrive Lite — Model Architecture

## 🎯 Overview

The NeuroDrive Lite system uses a hybrid AI architecture combining:

- Edge AI models for real-time inference
- Rule-based systems for deterministic safety logic
- Cloud-based LLMs for reasoning and explanation

This ensures:
- Low latency
- High reliability
- Scalable intelligence

---

## ⚙️ MODEL CATEGORIES

### 1. Edge AI Models (Real-Time Processing)

These models run locally and are responsible for time-critical tasks.

#### 👁️ Driver State (Sentinel)
- Model: MediaPipe Face Mesh
- Purpose: Extract facial landmarks
- Used for:
  - Eye Aspect Ratio (EAR)
  - Blink detection
  - Head pose estimation

---

#### 🚧 Road & Object Detection (Vision)
- Model: YOLOv8 Nano (YOLOv8n)
- Purpose: Detect vehicles and obstacles
- Output:
  - Bounding boxes
  - Object classification
- Optimization:
  - Lightweight, CPU-compatible

---

### 2. Rule-Based Models (Deterministic Logic)

Used for fast, explainable, and reliable computation.

#### 🚗 Driving Style (Pulse)
- Method: Threshold + pattern detection
- Inputs:
  - Speed
  - Acceleration
  - Braking
- Output:
  - Driving style classification

---

#### ⚠️ Collision Detection (Shield)
- Method: Physics-based calculation
- Formula:
  - Time-to-Collision (TTC)
- No ML required

---

#### 🌦️ Weather (Nimbus)
- Source: OpenWeather API
- Method: Rule-based risk multiplier

---

#### 📍 Zone Detection (GeoGuard)
- Source: Predefined dataset
- Method:
  - Haversine distance calculation

---

### 3. Hybrid Intelligence (Core AI)

#### 🔮 Predictive Risk Engine (Oracle)

- Type: Hybrid (Rule-based + LLM)
- Inputs:
  - All agent outputs
- Method:
  - Weighted risk scoring
  - Compound risk detection

---

### 4. LLM Layer (OpenRouter Integration)

Used ONLY for reasoning and explanation.

#### Models Used:
- openai/gpt-4o-mini (primary)
- mistral/mixtral (fallback)

---

#### Use Cases:
- Risk explanation
- Alert message generation
- Debug summarization

---

#### Design Constraint:
- LLM is NOT used for real-time detection
- Only triggered when:
  - risk_score > threshold
  - explanation required

---

## 🔄 MODEL FLOW

```text
Camera → MediaPipe → Sentinel
Camera → YOLO → Vision

Sensors → Pulse
GPS → GeoGuard
API → Nimbus

→ Shield (collision)

→ Oracle (fusion + prediction)

→ (Optional LLM reasoning)

→ Conductor → Guardian