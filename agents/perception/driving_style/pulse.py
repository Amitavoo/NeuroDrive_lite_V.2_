import time
from typing import List, Dict, Any, Deque
from collections import deque
import numpy as np
from core.agent_base import BaseAgent

class PulseAgent(BaseAgent):
    """
    Pulse (Driving Style Agent)
    Analyzes speed and acceleration patterns over time.
    """
    def __init__(self):
        super().__init__("pulse")
        self.HISTORY_SIZE = 50
        self.speed_history: Deque[float] = deque(maxlen=self.HISTORY_SIZE)
        self.accel_history: Deque[float] = deque(maxlen=self.HISTORY_SIZE)
        self.last_time = time.time()
        self.last_speed = 0.0
        
        # Thresholds
        self.HARSH_ACCEL = 4.5  # m/s^2
        self.HARSH_BRAKE = -6.5 # m/s^2
        self.SWERVE_THRESHOLD = 3.0

    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Processing driving metrics:
        - input_data can contain 'speed' (direct) or we can calculate it from deltas.
        """
        current_speed = float(input_data.get("speed", self.last_speed))
        now = time.time()
        dt = now - self.last_time
        if dt <= 0: dt = 0.1
        
        # 1. Calculate Acceleration (if not provided)
        # Using m/s for internal physics (converting km/h if needed)
        speed_ms = current_speed / 3.6
        last_speed_ms = self.last_speed / 3.6
        
        # Allow externally provided acceleration (simulation mode)
        accel = float(input_data.get("acceleration", (speed_ms - last_speed_ms) / dt))
        
        # 2. Update History
        self.speed_history.append(current_speed)
        self.accel_history.append(accel)
        self.last_speed = current_speed
        self.last_time = now
        
        # 3. Detect Events
        harsh_braking = accel < self.HARSH_BRAKE
        harsh_accel = accel > self.HARSH_ACCEL
        
        # 4. Calculate Stability Index (0-100)
        # Based on variance of acceleration (lower variance = more stable)
        if len(self.accel_history) > 5:
            accel_variance = np.var(list(self.accel_history))
            stability = max(0.0, 100.0 - (accel_variance * 5.0))
        else:
            stability = 100.0
            
        # 5. Driving Style Classification
        style = "Normal"
        risk_level = "low"
        signal = "driving_steady"
        
        avg_accel_abs = np.mean([abs(a) for a in self.accel_history]) if self.accel_history else 0
        
        if harsh_braking or harsh_accel or avg_accel_abs > 3.0:
            style = "Aggressive"
            risk_level = "high"
            signal = "harsh_maneuver_detected"
        elif avg_accel_abs < 1.2 and stability > 85:
            style = "Smooth"
            risk_level = "low"
            signal = "precision_driving"
        
        return self.create_response(
            signal=signal,
            confidence=0.92,
            risk_level=risk_level,
            key_metrics={
                "speed_kmh": round(current_speed, 1),
                "acceleration": round(accel, 2),
                "accel_stability_index": round(stability, 1),
                "driving_style": style,
                "harsh_braking_detected": harsh_braking,
                "harsh_accel_detected": harsh_accel,
                "average_g_force": round(avg_accel_abs / 9.81, 3)
            }
        )

pulse = PulseAgent()
