from typing import Dict, Any
from core.agent_base import BaseAgent
from services.weather_service.weather import weather_service
from services.location_service.location import location_service

class NimbusAgent(BaseAgent):
    """
    Nimbus (Weather Agent)
    Provides environment context via Weather Service.
    """
    def __init__(self):
        super().__init__("nimbus")

    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        loc = location_service.get_current_location()
        weather = weather_service.get_weather(loc['lat'], loc['lng'])
        
        condition = weather['condition']
        multiplier = weather['risk_multiplier']
        
        risk_level = "low"
        if multiplier > 1.6:
            risk_level = "high"
        elif multiplier > 1.2:
            risk_level = "medium"

        return self.create_response(
            signal=condition,
            confidence=1.0, # API data
            risk_level=risk_level,
            key_metrics={"risk_multiplier": multiplier}
        )

nimbus = NimbusAgent()
