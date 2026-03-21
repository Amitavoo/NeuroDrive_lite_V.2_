import json
import time
from typing import Dict, Any
from services.llm_service.llm import llm_service
from core.agent_base import BaseAgent

class HazardOrchestrator(BaseAgent):
    """
    INTEGRATED SAFETY & HAZARD ORCHESTRATOR (DroidCam Edition)
    Fuses biometric state and road perception into a unified risk command.
    """
    def __init__(self):
        super().__init__("orchestrator")
        self.baseline_smile = 0.9
        
    def process_integrated_logic(self, data: Dict[str, Any]) -> Dict[str, Any]:
        smile = float(data.get("smile_ratio", 0.9))
        perclos = float(data.get("perclos", 0.0))
        dist = float(data.get("closest_object_distance", 50.0))
        vsight_clear = bool(data.get("vsight_clear", True))
        stability = float(data.get("stability_index", 100.0))
        
        # 1. Biometric Analysis (Points)
        risk_score = 30.0 # Baseline
        
        # Mood adjustment
        mood = "NEUTRAL"
        mood_multiplier = 1.0
        if stability < 40.0:
            mood_multiplier = 2.0 # Stability Index penalty: Doubles stress penalty
            
        if smile >= 1.0:
            risk_score -= 10
            mood = "POSITIVE"
        elif smile < 0.85:
            risk_score += (20 * mood_multiplier)
            mood = "STRESSED"
            
        # Fatigue adjustment
        fatigue_pct = perclos * 100.0
        if perclos > 0.30:
            risk_score = 95.0
        elif perclos > 0.15:
            risk_score += 40.0
            
        # 2. Environment Perception
        hazard_in_vsight = not vsight_clear
        if hazard_in_vsight:
            if dist < 5.0:
                risk_score = max(risk_score, 90.0)
            elif dist < 15.0:
                risk_score = max(risk_score, 65.0)
        
        risk_score = max(0.0, min(100.0, risk_score))
        
        # 3. Decision Matrix
        if risk_score >= 86:
            level, command = "CRITICAL", "EMERGENCY_HAZARD_BRAKE + AUDIBLE_ALARM"
        elif risk_score >= 61:
            level, command = "HIGH", "ACTIVATE: Steering-Wheel Vibration + Audio Warning"
        elif risk_score >= 31:
            level, command = "MODERATE", "TRIGGER: Alert - Hazard Ahead / Stay Focused"
        else:
            level, command = "LOW", "DISPLAY: System Ready - Safe Drive"
            
        # 4. LLM Reasoning (Action Plan)
        prompt = f"""
        Role: Integrated Safety Orchestrator (DroidCam Edition)
        INPUT: Smile {smile:.2f} (Baseline {self.baseline_smile}), PERCLOS {perclos:.2f}. 
        DroidCam shows {'Hazard in V-Sight' if hazard_in_vsight else 'V-Sight Clear'} at {dist:.1f} meters. 
        Stability {stability:.0f}%.
        
        Calculated Risk: {risk_score:.0f}/100 ({level})
        Command: {command}
        
        Task: Provide a short justification for this action plan in 1 sentence.
        Return ONLY the sentence.
        """
        
        llm_resp = llm_service.analyze_risk(prompt)
        justification = llm_resp.get("response", "Risk levels require immediate attention.")
        
        return {
            "system_status": "ONLINE",
            "biometric_summary": {
                "mood": mood,
                "fatigue_level": f"{fatigue_pct:.1f}%"
            },
            "environment_summary": {
                "droidcam_vsight_clear": vsight_clear,
                "closest_object_distance": f"{dist:.1f}m",
                "lane_stability": f"{stability:.0f}%"
            },
            "final_risk_score": int(risk_score),
            "action_plan": {
                "command": command,
                "justification": justification
            }
        }

    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        # Glue for the standard agent pipeline
        return self.process_integrated_logic(input_data)

hazard_orchestrator = HazardOrchestrator()
