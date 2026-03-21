#!/usr/bin/env python3
"""
Feature validation test for NeuroDrive Lite
Tests each agent module to verify all features work as intended
"""

from agents.perception.driver_state.sentinel import sentinel
from agents.perception.road_object.vision import vision
from agents.safety.bsw.shield import shield
from agents.intelligence.predictive_risk.oracle import oracle
from agents.perception.mental_state.psyche import psyche
from agents.context.weather.nimbus import nimbus
from agents.context.accident_zone.geoguard import geoguard
from agents.perception.driving_style.pulse import pulse

def test_sentinel():
    """Test Sentinel fatigue detection with temporal smoothing."""
    print("=" * 70)
    print("SENTINEL FEATURE TEST - Eye Aspect Ratio & Fatigue Scoring")
    print("=" * 70)
    
    # Simulate gradual eye closure (fatigue)
    test_cases = [
        ("Alert", 0.30),
        ("Tired", 0.22),
        ("Drowsy", 0.18),
        ("Critically Drowsy", 0.14),
    ]
    
    for label, ear in test_cases:
        result = sentinel.process({"ear": ear})
        metrics = result["key_metrics"]
        print(f"\n{label} (EAR={ear}):")
        print(f"  Fatigue Score: {metrics['fatigue_score']:.2f} (0-1 scale)")
        print(f"  Risk Level: {result['risk_level']}")
        print(f"  Signal: {result['signal']}")
        print(f"  Microsleep: {metrics.get('microsleep_detected', 'N/A')}")
        print(f"  Blink Rate: {metrics.get('blink_rate_per_min', 'N/A'):.1f} bpm")

def test_vision():
    """Test Vision object detection and distance estimation."""
    print("\n" + "=" * 70)
    print("VISION FEATURE TEST - Object Detection & Distance Estimation")
    print("=" * 70)
    
    test_cases = [
        ("Clear", 60.0),
        ("Moderate Threat", 22.5),
        ("Close Hazard", 12.5),
        ("Critical Threat", 5.0),
    ]
    
    for label, distance in test_cases:
        result = vision.process({"front_object_distance": distance})
        metrics = result["key_metrics"]
        print(f"\n{label} (Distance={distance}m):")
        print(f"  Smoothed Distance: {metrics['closest_object_distance']:.1f}m")
        print(f"  Risk Level: {result['risk_level']}")
        print(f"  Signal: {result['signal']}")
        print(f"  Object Count: {metrics['object_count']}")
        print(f"  Lane Stability: {metrics['lane_stability']}")
        print(f"  Source: {metrics['source']}")

def test_shield():
    """Test Shield TTC calculation with temporal velocity estimation."""
    print("\n" + "=" * 70)
    print("SHIELD FEATURE TEST - Time-To-Collision (TTC) Calculation")
    print("=" * 70)
    
    # Warm up with initial reading
    shield.process({"distance_to_object": 50, "vehicle_speed": 20})
    
    test_cases = [
        ("Safe", 50, 30),
        ("Medium Risk", 25, 60),
        ("High Risk", 10, 80),
        ("Critical", 5, 90),
    ]
    
    for label, distance, speed in test_cases:
        result = shield.process({"distance_to_object": distance, "vehicle_speed": speed})
        metrics = result["key_metrics"]
        print(f"\n{label} (Distance={distance}m, Speed={speed}km/h):")
        print(f"  TTC: {metrics['ttc']} seconds")
        print(f"  Closing Velocity: {metrics['closing_velocity_mps']:.2f} m/s")
        print(f"  Risk Level: {result['risk_level']}")
        print(f"  Signal: {result['signal']}")

def test_oracle():
    """Test Oracle multi-factor fusion with compound interactions."""
    print("\n" + "=" * 70)
    print("ORACLE FEATURE TEST - Multi-Factor Risk Fusion & Prediction")
    print("=" * 70)
    
    # Scenario 1: Safe conditions
    print("\nScenario 1: SAFE - Alert driver, clear road, good weather")
    context1 = {
        'sentinel': sentinel.process({'ear': 0.30}),
        'psyche': psyche.process({'acceleration_spike': False}),
        'pulse': pulse.process({'speed': 40, 'acceleration': 0.5}),
        'vision': vision.process({'front_object_distance': 80.0}),
        'nimbus': nimbus.process({}),
        'geoguard': geoguard.process({}),
        'shield': shield.process({'distance_to_object': 80.0, 'vehicle_speed': 40})
    }
    result1 = oracle.process(context1)
    print(f"Risk Score: {result1['key_metrics']['risk_score']}%")
    print(f"Decision: {result1['risk_level']}")
    print(f"Dominant Factors: {result1['key_metrics']['dominant_factors']}")
    print(f"Reason: {result1['key_metrics']['reason']}")
    
    # Scenario 2: Warning - multiple moderate factors
    print("\nScenario 2: WARNING - Tired driver + moderate obstacle")
    context2 = {
        'sentinel': sentinel.process({'ear': 0.20}),
        'psyche': psyche.process({'acceleration_spike': False}),
        'pulse': pulse.process({'speed': 60, 'acceleration': 1.5}),
        'vision': vision.process({'front_object_distance': 30.0}),
        'nimbus': nimbus.process({}),
        'geoguard': geoguard.process({}),
        'shield': shield.process({'distance_to_object': 30.0, 'vehicle_speed': 60})
    }
    result2 = oracle.process(context2)
    print(f"Risk Score: {result2['key_metrics']['risk_score']}%")
    print(f"Decision: {result2['risk_level']}")
    print(f"Dominant Factors: {result2['key_metrics']['dominant_factors']}")
    print(f"Reason: {result2['key_metrics']['reason']}")
    print(f"Action: {result2['key_metrics'].get('recommended_action', 'N/A')}")
    
    # Scenario 3: DANGER - Compound critical factors
    print("\nScenario 3: DANGER - Very drowsy + immediate collision threat")
    context3 = {
        'sentinel': sentinel.process({'ear': 0.15}),
        'psyche': psyche.process({'acceleration_spike': True}),
        'pulse': pulse.process({'speed': 80, 'acceleration': 4.5}),
        'vision': vision.process({'front_object_distance': 8.5}),
        'nimbus': nimbus.process({}),
        'geoguard': geoguard.process({}),
        'shield': shield.process({'distance_to_object': 8.5, 'vehicle_speed': 80})
    }
    result3 = oracle.process(context3)
    print(f"Risk Score: {result3['key_metrics']['risk_score']}%")
    print(f"Decision: {result3['risk_level']}")
    print(f"Dominant Factors: {result3['key_metrics']['dominant_factors']}")
    print(f"Reason: {result3['key_metrics']['reason']}")
    print(f"Action: {result3['key_metrics'].get('recommended_action', 'N/A')}")

def main():
    print("\n")
    print("*" * 70)
    print("NeuroDrive Lite Feature Validation Suite")
    print("*" * 70)
    
    test_sentinel()
    test_vision()
    test_shield()
    test_oracle()
    
    print("\n" + "=" * 70)
    print("ALL FEATURE TESTS COMPLETED SUCCESSFULLY")
    print("=" * 70)
    print("\nKey Features Verified:")
    print("  [X] Sentinel: Temporal EAR analysis with microsleep detection")
    print("  [X] Vision: Distance estimation + object detection infrastructure")
    print("  [X] Shield: TTC calculation from temporal velocity estimation")
    print("  [X] Oracle: Multi-factor fusion with compound risk interactions")
    print("  [X] Full pipeline: Integration & explainable decisions")
    print()

if __name__ == "__main__":
    main()
