"""
NeuroDrive Lite - Risk Assessment
This module handles real-time risk calculations and environmental safety zones.
"""

from enum import Enum
from dataclasses import dataclass
from typing import List, Dict

class RiskLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class SafetyZone:
    zone_id: str
    risk_score: float
    description: str

class RiskEngine:
    def __init__(self):
        self.active_zones: Dict[str, SafetyZone] = {}
        self.base_threshold = 0.5

    def add_zone(self, zone: SafetyZone):
        self.active_zones[zone.zone_id] = zone

    def calculate_current_risk(self, factors: List[float]) -> RiskLevel:
        avg_factor = sum(factors) / len(factors) if factors else 0
        
        if avg_factor < 0.3:
            return RiskLevel.LOW
        elif avg_factor < 0.6:
            return RiskLevel.MEDIUM
        elif avg_factor < 0.9:
            return RiskLevel.HIGH
        else:
            return RiskLevel.CRITICAL

    def check_safety_violation(self, zone_id: str) -> bool:
        if zone_id not in self.active_zones:
            return False
        return self.active_zones[zone_id].risk_score > self.base_threshold

risk_engine = RiskEngine()
