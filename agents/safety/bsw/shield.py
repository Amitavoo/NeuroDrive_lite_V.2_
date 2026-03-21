from typing import Dict, Any
import time
from collections import deque
from core.agent_base import BaseAgent

class ShieldAgent(BaseAgent):
    """
    Shield (Collision Agent)
    High Priority mechanism checking Time-To-Collision (TTC) with temporal analysis.
    Features: Distance/time history tracking, closing velocity estimation, predictive TTC.
    """
    def __init__(self):
        super().__init__("shield")
        self.distance_history = deque(maxlen=10)      # Last 10 distance readings
        self.time_history = deque(maxlen=10)          # Corresponding timestamps
        self.last_update = None

    def estimate_closing_velocity(self) -> float:
        """
        Estimate how fast we're approaching the nearest object.
        Returns velocity in m/s (positive = getting closer).
        """
        if len(self.distance_history) < 2:
            return 0.0
        
        distances = list(self.distance_history)
        times = list(self.time_history)
        
        # Use last 5 samples for stability
        recent_dist = distances[-5:]
        recent_times = times[-5:]
        
        if len(recent_dist) < 2:
            return 0.0
        
        # Distance change (positive if getting closer)
        total_dist_change = recent_dist[0] - recent_dist[-1]
        total_time = recent_times[-1] - recent_times[0]
        
        if total_time < 0.05:  # Too short to measure reliably
            return 0.0
        
        closing_velocity = total_dist_change / total_time
        return max(0.0, closing_velocity)  # Only positive closing velocities

    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        d_to_obj = input_data.get("distance_to_object", 50)
        v_speed = input_data.get("vehicle_speed", 20)  # km/h
        
        current_time = time.time()
        
        # Track distance and time
        self.distance_history.append(d_to_obj)
        self.time_history.append(current_time)
        
        # Estimate closing velocity from history
        closing_velocity_mps = self.estimate_closing_velocity()
        
        # Calculate TTC
        ttc = float('inf')
        if closing_velocity_mps > 0.5:  # Moving closer at > 0.5 m/s
            ttc = d_to_obj / closing_velocity_mps
        
        # Also consider vehicle speed as factor
        if v_speed > 10:
            v_mps = v_speed * (1000.0 / 3600.0)  # km/h to m/s
            speed_based_ttc = d_to_obj / v_mps
            # Use more conservative estimate
            if speed_based_ttc < ttc:
                ttc = speed_based_ttc

        signal = "safe"
        risk_level = "low"
        
        if ttc < 1.5:
            signal = "collision_critical"
            risk_level = "critical"
        elif ttc < 2.5:
            signal = "collision_risk"
            risk_level = "high"
        elif ttc < 4.0:
            signal = "caution"
            risk_level = "medium"

        return self.create_response(
            signal=signal,
            confidence=0.98,
            risk_level=risk_level,
            key_metrics={
                "ttc": round(ttc, 2) if ttc < 100 else float('inf'),
                "distance_m": round(d_to_obj, 2),
                "closing_velocity_mps": round(closing_velocity_mps, 2),
                "vehicle_speed_kmh": round(v_speed, 2)
            }
        )

shield = ShieldAgent()
