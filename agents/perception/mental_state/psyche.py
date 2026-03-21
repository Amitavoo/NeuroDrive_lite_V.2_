import random
from typing import Dict, Any
from core.agent_base import BaseAgent

class PsycheAgent(BaseAgent):
    """
    Psyche (Mental State Agent)
    Detects emotion based on visual and behavioral cues.
    """
    def __init__(self):
        super().__init__("psyche")
        self.stress_level = 0.0

    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        # Simulated behavioral data input
        speed_spike = input_data.get("acceleration_spike", False)
        
        if speed_spike:
            self.stress_level = min(1.0, self.stress_level + 0.3)
        else:
            self.stress_level = max(0.0, self.stress_level - 0.05)
            
        signal = "calm"
        risk_level = "low"
        
        if self.stress_level >= 0.7:
            signal = "angry"
            risk_level = "high"
        elif self.stress_level >= 0.4:
            signal = "stressed"
            risk_level = "medium"

        return self.create_response(
            signal=signal,
            confidence=0.8,
            risk_level=risk_level,
            key_metrics={"stress_level": self.stress_level}
        )

psyche = PsycheAgent()
