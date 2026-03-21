import os
from dotenv import load_dotenv

# Load environment variables if .env exists
load_dotenv()

class Config:
    PROJECT_NAME = "NeuroDrive Lite"
    DEBUG = os.getenv("DEBUG", "False") == "True"
    
    # APIs
    OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "mock_key")
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "mock_key")
    # Hardware / Camera Settings
    ROAD_CAMERA_URL = os.getenv("ROAD_CAMERA_URL", "http://192.168.1.11:8080/video")
    MODEL_NAME = os.getenv("MODEL_NAME", "openai/gpt-4o-mini")

config = Config()
