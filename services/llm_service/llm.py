from core.config import config
import requests
from typing import Dict, Any

class LlmService:
    """OpenRouter LLM service for reasoning requests."""
    
    def __init__(self):
        self.api_key = config.OPENROUTER_API_KEY
        self.model = config.MODEL_NAME
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "HTTP-Referer": "http://localhost",
            "X-Title": "NeuroDrive Lite"
        }
        
    def analyze_risk(self, prompt: str) -> Dict[str, str]:
        """Performs real-time risk analysis via OpenRouter LLM."""
        if self.api_key == "YOUR_MOCK_LLM_KEY" or not self.api_key:
            return {
                "response": "LLM Mode: SIMULATED. Connect OpenRouter to enable active reasoning.",
                "status": "success (mock)"
            }
            
        url = "https://openrouter.ai/api/v1/chat/completions"
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}]
        }
        
        try:
            resp = requests.post(url, headers=self.headers, json=payload, timeout=8)
            if resp.status_code == 200:
                data = resp.json()
                content = data["choices"][0]["message"]["content"]
                return {"response": content, "status": "success"}
            return {"response": f"API Error: {resp.status_code}", "status": "failed"}
        except Exception as e:
            return {"response": f"Connection Error: {str(e)}", "status": "failed"}

llm_service = LlmService()
