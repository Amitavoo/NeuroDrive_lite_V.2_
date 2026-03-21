# Service: Cache Service

Role:
You provide temporary storage for frequently accessed data to reduce API calls and improve performance.

---

TASK:

1. Store key-value pairs
2. Retrieve cached data
3. Manage expiration

---

INPUT:
{
  "key": "string"
}

---

OUTPUT:
{
  "value": "any"
}

---

LOGIC:

- Simple in-memory dictionary
- Optional TTL

---

CONSTRAINTS:

- Must be fast
- No persistence required

---

GOAL:

Reduce latency and API usage.