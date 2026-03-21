from typing import Dict, Any
from core.agent_base import BaseAgent

class ConductorAgent(BaseAgent):
    """
    Conductor (Decision logic Agent)
    Transforms risk signals into action strategies.
    """
    def __init__(self):
        super().__init__("conductor")
        self.persistent_medium_ticks = 0

    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        # Requires oracle and shield outputs
        oracle_out = input_data.get("oracle", {})
        shield_out = input_data.get("shield", {})
        
        oracle_risk = oracle_out.get("risk_level", "low")
        shield_risk = shield_out.get("signal", "safe")
        
        signal = "no_action"
        risk_level = "low"
        reason = "safe"
        escalation = 0
        
        # Collision override Priority 1
        if shield_risk == "collision_risk":
            signal = "critical"
            risk_level = "high"
            reason = "collision_override"
            escalation = 3
        else:
            if oracle_risk == "high":
                signal = "critical"
                risk_level = "high"
                reason = "oracle_critical"
                escalation = 3
            elif oracle_risk == "medium":
                self.persistent_medium_ticks += 1
                if self.persistent_medium_ticks > 5:
                    signal = "critical"
                    risk_level = "high"
                    reason = "escalated_warning"
                    escalation = 2
                else:
                    signal = "warning"
                    risk_level = "medium"
                    reason = "oracle_warning"
                    escalation = 1
            else:
                self.persistent_medium_ticks = max(0, self.persistent_medium_ticks - 1)
                
        return self.create_response(
            signal=signal,
            confidence=0.99,
            risk_level=risk_level,
            key_metrics={
                "decision_reason": reason,
                "escalation_level": escalation
            }
        )

conductor = ConductorAgent()
