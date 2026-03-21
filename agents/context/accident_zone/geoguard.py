from typing import Dict, Any
from core.agent_base import BaseAgent
from services.location_service.location import location_service
import math

class GeoGuardAgent(BaseAgent):
    """
    GeoGuard (Accident Zone Agent)
    Checks if current location is near a known hazard zone.
    """
    def __init__(self):
        super().__init__("geoguard")
        # Mock dataset: [lat, lng, hazard_type, radius]
        self.hazard_zones = [
            {"lat": 37.7749, "lng": -122.4194, "type": "sharp_turn", "radius": 100},
            {"lat": 37.7849, "lng": -122.4094, "type": "accident_hotspot", "radius": 200}
        ]

    def haversine(self, lat1, lon1, lat2, lon2):
        # Math for distance in meters
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = (math.sin(dlat / 2) * math.sin(dlat / 2) +
             math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
             math.sin(dlon / 2) * math.sin(dlon / 2))
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return 6371000 * c

    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        loc = location_service.get_current_location()
        
        signal = "safe_zone"
        risk_level = "low"
        distance_to_zone = 9999.0
        active_zone = None
        
        for zone in self.hazard_zones:
            dist = self.haversine(loc['lat'], loc['lng'], zone['lat'], zone['lng'])
            if dist < distance_to_zone:
                distance_to_zone = dist
                if dist < zone['radius']:
                    signal = "danger_zone"
                    risk_level = "high"
                    active_zone = zone['type']
                elif dist < zone['radius'] + 200:
                    signal = "approaching_zone"
                    risk_level = "medium"
                    active_zone = zone['type']

        return self.create_response(
            signal=signal,
            confidence=0.9,
            risk_level=risk_level,
            key_metrics={
                "distance_to_zone": distance_to_zone,
                "zone_type": active_zone or "none"
            }
        )

geoguard = GeoGuardAgent()
