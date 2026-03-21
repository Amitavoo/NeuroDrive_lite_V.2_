# Service: Location Service

Role:
You provide real-time or simulated location data for the system.

---

TASK:

1. Provide current GPS coordinates
2. Simulate movement if needed

---

INPUT:
(optional)

---

OUTPUT:
{
  "lat": number,
  "lng": number
}

---

LOGIC:

- Use device GPS OR
- Use static/demo location

---

CONSTRAINTS:

- Must be lightweight
- Must always return valid data

---

GOAL:

Enable location-based intelligence (GeoGuard).