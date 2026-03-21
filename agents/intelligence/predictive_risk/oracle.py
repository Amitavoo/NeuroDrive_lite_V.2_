from typing import Dict, Any
from core.agent_base import BaseAgent

class OracleAgent(BaseAgent):
    """
    Oracle (Predictive Risk Fusion Agent)
    Fuses multi-agent data into a unified risk score.
    Features: weighted fusion + multiplicative compounding + explainable dominant factors.
    """
    def __init__(self):
        super().__init__("oracle")
        # Optimized Weights for Safety Fusion
        self.weights = {
            "shield": 0.40,      # Collision is highest priority
            "sentinel": 0.25,    # Driver fatigue is critical
            "vision": 0.15,      # Environment awareness
            "psyche": 0.10,      # Driver stress
            "geoguard": 0.05,    # Zone risk
            "nimbus": 0.05       # Weather context
        }
        
    def _map_risk_to_score(self, level: str) -> float:
        mapping = {"none": 0.0, "low": 0.2, "medium": 0.4, "high": 0.7, "critical": 1.0}
        return mapping.get(level.lower(), 0.0)

    def process(self, results: Dict[str, Any]) -> Dict[str, Any]:
        risk_components = {}

        # 1) Normalize and weight inputs
        for agent_id, weight in self.weights.items():
            agent_result = results.get(agent_id, {})
            risk_level = agent_result.get("risk_level", "low")
            raw_score = self._map_risk_to_score(risk_level)

            if agent_id == "sentinel":
                raw_score = agent_result.get("key_metrics", {}).get("fatigue_score", raw_score)
            elif agent_id == "shield":
                ttc = agent_result.get("key_metrics", {}).get("ttc", float("inf"))
                if ttc < 1.5:
                    raw_score = 1.0
                elif ttc < 2.5:
                    raw_score = 0.85
                elif ttc < 4.0:
                    raw_score = 0.60
                elif ttc < 6.0:
                    raw_score = 0.30

            risk_components[agent_id] = {
                "score": float(raw_score),
                "weighted": float(raw_score) * weight,
                "level": risk_level,
            }

        # 2) Stability Fusion (Volatility Filter)
        # ----------------------------------------
        s_result = results.get("sentinel", {}).get("key_metrics", {})
        p_result = results.get("pulse", {}).get("key_metrics", {})
        
        smile_stab = float(s_result.get("smile_stability", 100.0))
        accel_stab = float(p_result.get("accel_stability_index", 100.0))
        
        # Combined Stability Index
        stability_index = (smile_stab + accel_stab) / 2.0
        
        # 3) Base weighted risk
        base_risk = sum(c["weighted"] for c in risk_components.values())

        # 4) Compound multiplier & Volatility Adjustment
        factors_present = sum(1 for c in risk_components.values() if c["score"] > 0.40)
        compound_multiplier = 1.0 + max(0, factors_present - 1) * 0.15

        # --- DRIVING STABILITY MULTIPLIER ---
        # If stability is low (jittery), risk increases. 
        # (1 - stability_index/100) range: 0.0 (perfect) to 1.0 (deadly jitter)
        volatility_multiplier = 1.0 + (1.0 - (stability_index / 100.0))
        
        fatigue = risk_components.get("sentinel", {}).get("score", 0.0)
        collision = risk_components.get("shield", {}).get("score", 0.0)
        weather = risk_components.get("nimbus", {}).get("score", 0.0)

        # Critical interaction effects
        if fatigue > 0.50 and collision > 0.60:
            compound_multiplier *= 1.4
        
        # Final Total Risk (Weighted * Compound * Volatility)
        total_risk = min(1.0, base_risk * compound_multiplier * volatility_multiplier)

        # 5) Hard floor if any critical agent triggered
        has_critical = any(str(c["level"]).lower() == "critical" for c in risk_components.values())
        if has_critical:
            total_risk = max(total_risk, 0.85)

        risk_score_pct = round(total_risk * 100, 1)

        # 5) Dominant factors (top-2 by weighted contribution)
        factor_map = {
            "shield": "Collision Threat",
            "sentinel": "Driver Fatigue",
            "vision": "Road Obstacle",
            "psyche": "Cognitive Stress",
            "geoguard": "Hazardous Zone",
            "nimbus": "Atmospheric Condition",
        }
        top_factors = sorted(risk_components.items(), key=lambda kv: kv[1]["weighted"], reverse=True)[:2]
        dominant_factors = [factor_map.get(k, k.title()) for k, v in top_factors if v["score"] > 0.30]
        dominant_label = ", ".join(dominant_factors) if dominant_factors else "Baseline"

        # 6) Risk state
        if risk_score_pct >= 75:
            signal, level = "panic", "DANGER"
        elif risk_score_pct >= 45:
            signal, level = "caution", "WARNING"
        else:
            signal, level = "normal", "SAFE"

        # 7) Explainability / recommendation with Stability Logic
        if level == "DANGER":
            if fatigue > 0.6 and stability_index < 40:
                action = "IMMEDIATE EMERGENCY STOP - CONTROL LOST"
                reason = f"CRITICAL: Driver has lost physical stability (Stability {stability_index:.0f}%) while fatigue is critical."
                signal = "emergency_alert"
            else:
                action = "Slow down immediately and prepare to brake."
                reason = f"CRITICAL: compounded risk from {dominant_label}."
        elif level == "WARNING":
            if fatigue > 0.6 and stability_index > 80:
                action = "Suggest rest at next opportunity."
                reason = f"ADVISORY: Driver is fatigued but currently maintaining stable control (Stability {stability_index:.0f}%)."
            else:
                action = "Increase caution and maintain safer following distance."
                reason = f"ADVISORY: elevated risk driven by {dominant_label}."
        else:
            action = None
            reason = "Operational state: SAFE. No high-risk compound pattern detected."

        return self.create_response(
            signal=signal,
            confidence=0.98,
            risk_level=level,
            key_metrics={
                "risk_score": risk_score_pct,
                "stability_index": round(stability_index, 1),
                "dominant_factors": dominant_label,
                "reason": reason,
                "recommended_action": action,
                "component_breakdown": {k: round(v["score"], 2) for k, v in risk_components.items()},
            },
        )

oracle = OracleAgent()
