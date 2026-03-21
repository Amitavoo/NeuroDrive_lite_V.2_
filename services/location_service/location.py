from typing import Dict, Any

class LocationService:
    """Simulated GPS and location data provider."""
    
    def __init__(self):
        # Default mock position
        self.current_lat = 37.7749
        self.current_lng = -122.4194

    def get_current_location(self) -> Dict[str, float]:
        """Returns current (simulated) GPS coordinates."""
        # In a real app, this would read from the hardware GPS sensor
        return {
            "lat": self.current_lat,
            "lng": self.current_lng
        }
        
    def simulate_movement(self, lat_offset: float, lng_offset: float):
        self.current_lat += lat_offset
        self.current_lng += lng_offset

location_service = LocationService()
