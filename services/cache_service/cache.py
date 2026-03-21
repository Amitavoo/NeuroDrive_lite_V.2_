import time
from typing import Any, Dict

class CacheService:
    """In-memory cache for API responses and temporary data."""
    def __init__(self):
        self._cache: Dict[str, Dict[str, Any]] = {}

    def set(self, key: str, value: Any, ttl_seconds: int = 300):
        self._cache[key] = {
            "value": value,
            "expires_at": time.time() + ttl_seconds
        }

    def get(self, key: str) -> Any:
        entry = self._cache.get(key)
        if not entry:
            return None
        
        if time.time() > entry["expires_at"]:
            del self._cache[key]
            return None
            
        return entry["value"]

cache_service = CacheService()
