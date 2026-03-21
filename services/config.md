# Service: Config

Role:
You manage system configuration and API keys.

---

TASK:

1. Store API keys
2. Provide configuration values

---

DATA:

- OPENROUTER_API_KEY
- OPENWEATHER_API_KEY
- MODEL_NAME

---

CONSTRAINTS:

- Never expose keys publicly
- Use environment variables

---

GOAL:

Centralize configuration for the system.