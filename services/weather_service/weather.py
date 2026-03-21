import requests
import os
from typing import Dict, Any
from dotenv import load_dotenv
from services.cache_service.cache import cache_service

load_dotenv()

class WeatherService:
    """
    WeatherService providing real-time environmental awareness.
    Integrates OpenWeatherMap API with fallback simulation logic.
    """
    def __init__(self):
        self.api_key = os.getenv("OPENWEATHER_API_KEY")
        self.is_mock = self.api_key == "YOUR_MOCK_WEATHER_KEY" or not self.api_key

    def get_weather(self, lat: float, lng: float) -> Dict[str, Any]:
        cache_key = f"weather_{round(lat, 2)}_{round(lng, 2)}"
        cached_result = cache_service.get(cache_key)
        
        if cached_result:
            return cached_result
            
        # Production API Bridge
        if not self.is_mock:
            print(f"[WEATHER] Attempting live API call for {lat}, {lng}...")
            try:
                url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lng}&appid={self.api_key}"
                response = requests.get(url, timeout=5)
                if response.status_code == 200:
                    data = response.json()
                    main_weather = data['weather'][0]['main'].lower()
                    
                    # Unified Condition Mapping
                    if "clear" in main_weather:
                        condition, mult = "clear", 1.0
                    elif any(x in main_weather for x in ["rain", "drizzle", "mist"]):
                        condition, mult = "rain", 1.5
                    elif any(x in main_weather for x in ["fog", "haze", "mist", "smoke"]):
                        condition, mult = "fog", 1.8
                    elif "snow" in main_weather:
                        condition, mult = "snow", 2.0
                    else:
                        condition, mult = "cloudy", 1.2
                        
                    result = {"condition": condition, "risk_multiplier": mult}
                    cache_service.set(cache_key, result, ttl_seconds=600)
                    return result
            except Exception as e:
                print(f"Weather API Error: {e}. Falling back to simulation.")

        # Fallback Simulation Logic (If key is missing or API errors)
        print(f"[WEATHER] Running in MOCK/SIMULATION mode for {lat}, {lng}...")
        mock_val = (lat + lng) % 3
        if mock_val < 1:
            condition, mult = "clear", 1.0
        elif mock_val < 2:
            condition, mult = "rain", 1.5
        else:
            condition, mult = "fog", 1.8
            
        result = {"condition": condition, "risk_multiplier": mult}
        cache_service.set(cache_key, result, ttl_seconds=300)
        return result

weather_service = WeatherService()
