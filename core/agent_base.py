import datetime
import time
import random
from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseAgent(ABC):
    """Base class for all NeuroDrive Lite agents."""

    def __init__(self, agent_id: str):
        self.agent_id = agent_id

    @abstractmethod
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process input data and return structured output."""
        pass

    def create_response(
        self,
        signal: str,
        confidence: float,
        risk_level: str,
        key_metrics: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Return the standardized output format with added processing delay for realism."""
        # Simulated agent processing delay (8-15ms)
        time.sleep(random.uniform(0.008, 0.015))
        
        return {
            "id": self.agent_id,
            "signal": signal,
            "confidence": confidence,
            "risk_level": risk_level,
            "key_metrics": key_metrics,
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
        }
