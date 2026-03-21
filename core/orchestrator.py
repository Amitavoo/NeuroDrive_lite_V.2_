from typing import Dict, Any, List
import time

from agents.perception.driver_state.sentinel import sentinel
from agents.perception.mental_state.psyche import psyche
from agents.perception.driving_style.pulse import pulse
from agents.perception.road_object.vision import vision
from agents.context.weather.nimbus import nimbus
from agents.context.accident_zone.geoguard import geoguard
from agents.safety.bsw.shield import shield
from agents.intelligence.predictive_risk.oracle import oracle
from agents.decision.decision.conductor import conductor
from agents.action.intervention.guardian import guardian

class Orchestrator:
    """
    NeuroDrive Lite Orchestrator
    Manages the multi-agent pipeline: Perception -> Context -> Safety -> Intelligence -> Decision -> Action
    """
    def __init__(self):
        # Layer 1: Perception
        self.perception_agents = [sentinel, psyche, pulse, vision]
        # Layer 2: Context
        self.context_agents = [nimbus, geoguard]
        # Layer 3: Safety
        self.safety_agents = [shield]
        # Layer 4: Intelligence
        self.intelligence_agents = [oracle]
        # Layer 5: Decision
        self.decision_agents = [conductor]
        # Layer 6: Action
        self.action_agents = [guardian]

    def run_cycle(self, raw_input: Dict[str, Any]) -> Dict[str, Any]:
        """Runs one full iteration of the multi-agent safety pipeline."""
        
        start_time = time.time()
        results = {}

        # 1. Perception Layer (Simulating Parallel Execution)
        # Vision needs road_frame from input
        for agent in self.perception_agents:
            if agent.agent_id == "vision":
                # Vision gets road_frame directly
                results[agent.agent_id] = agent.process(raw_input)
            else:
                results[agent.agent_id] = agent.process(raw_input)

        # 2. Context Layer
        for agent in self.context_agents:
            results[agent.agent_id] = agent.process(raw_input)

        # 3. Safety Layer
        # Needs input from Perception (vision) and Sensors
        vision_metrics = results["vision"]["key_metrics"]
        results[shield.agent_id] = shield.process({
            "distance_to_object": vision_metrics.get("closest_object_distance", 50),
            "vehicle_speed": raw_input.get("speed", 20)
        })

        # 4. Intelligence Layer (Fusion)
        # Oracle takes all previous results
        results[oracle.agent_id] = oracle.process(results)

        # 5. Decision Layer
        results[conductor.agent_id] = conductor.process(results)

        # 6. Action Layer
        results[guardian.agent_id] = guardian.process(results)

        end_time = time.time()
        latency_ms = (end_time - start_time) * 1000
        
        return {
            "agent_results": results,
            "latency_ms": latency_ms,
            "timestamp": time.time()
        }

orchestrator = Orchestrator()
