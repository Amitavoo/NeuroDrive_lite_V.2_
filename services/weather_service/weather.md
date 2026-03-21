# Service: Weather Service

Role:
You provide real-time environmental data using external weather APIs.

---

TASK:

1. Fetch weather using location
2. Normalize conditions
3. Return usable data for Nimbus

---

INPUT:
{
  "lat": number,
  "lng": number
}

---

OUTPUT:
{
  "condition": "clear | rain | fog",
  "risk_multiplier": float
}

---

LOGIC:

- Call OpenWeather API
- Map conditions to risk:
  rain → 1.5
  fog → 1.8
  clear → 1.0

---

CONSTRAINTS:

- Cache results (5–10 min)
- Avoid repeated API calls

---

GOAL:

Provide stable environmental context for risk calculation.