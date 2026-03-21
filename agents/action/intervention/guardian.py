from typing import Dict, Any
from core.agent_base import BaseAgent
from services.llm_service.llm import llm_service

class GuardianAgent(BaseAgent):
    """
    Guardian (Intervention Output Agent)
    Triggers alarms, voice prompts, and simulated haptic feedback.
    Enhanced with Priority-Interrupt logic.
    """
    def __init__(self):
        super().__init__("guardian")
        self.cooldown = 0
        self.last_alert_priority = 0 # 0=none, 1=low, 2=med, 3=high, 4=critical

    def _map_prio(self, rl: str) -> int:
        p_map = {"safe": 1, "warning": 3, "danger": 4, "none": 0}
        return p_map.get(rl.lower(), 0)

    def process(self, results: Dict[str, Any]) -> Dict[str, Any]:
        # Extract risk from Oracle
        oracle_risk = results.get("oracle", {})
        risk_level = oracle_risk.get("risk_level", "SAFE")
        current_prio = self._map_prio(risk_level)
        
        alert_type = "NONE"
        alert_message = ""
        
        # LOGIC: Override cooldown if priority is higher than last alert
        is_high_priority_interrupt = current_prio >= 4 and current_prio > self.last_alert_priority
        
        if self.cooldown == 0 or is_high_priority_interrupt:
            if risk_level == "DANGER":
                alert_type = "voice"
                alert_message = "High collision risk detected. Please slow down immediately."
            elif risk_level == "WARNING":
                alert_type = "audio"
                alert_message = "Alert: High collision risk, driver stress detected."
            elif risk_level == "SAFE":
                alert_type = "NONE"
                alert_message = ""
            
            if alert_type != "NONE":
                self.cooldown = 15 # Wait 15 cycles for next non-critical alert
                self.last_alert_priority = current_prio
        else:
            self.cooldown -= 1
            if self.cooldown == 0:
                self.last_alert_priority = 0

        return self.create_response(
            signal="active" if alert_type != "NONE" else "monitoring",
            confidence=1.0,
            risk_level=risk_level,
            key_metrics={
                "alert_type": alert_type,
                "alert_message": alert_message,
                "cooldown_remaining": self.cooldown
            }
        )

guardian = GuardianAgent()
