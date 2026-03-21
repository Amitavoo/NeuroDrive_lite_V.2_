from agents.perception.driver_state.sentinel import sentinel
import time

print("Testing Sentinel Simulation Mode...")
result = sentinel.process({"ear": 0.3})
print(f"Result for EAR 0.3: {result}")

result = sentinel.process({"ear": 0.1})
print(f"Result for EAR 0.1: {result}")
