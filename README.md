## Live API, WebSocket, and Device Protocols

- **REST API:** All dashboard endpoints are served under `/api` (documented at `/scalar`).
- **Dashboard WebSocket:** Connect to `WS /api/ws`. Emits JSON envelopes `{ "type": "reading.created" | "alert.created" | "actuator.state_changed", "payload": { ... } }`.
- **Simulation Mode (Default):** Run `docker compose up -d` and `alembic upgrade head`. Seeded simulation sensors (`interval = 5s`, `tracking_enabled = true`) emit live readings automatically without hardware or an MQTT broker.
- **Device HTTP (`protocol = "http"`):**
  - `GET /api/devices/{device_id}/sampling` returns `{ sampling_interval_seconds, tracking_enabled }`.
  - `POST /api/devices/{device_id}/readings` accepts `{ "value": 0.41, "unit": "vwc" }`.
- **Optional MQTT (`protocol = "mqtt"`):**
  - Start broker profile: `docker compose --profile mqtt up -d`
  - Publish readings to `greenhouse/devices/{device_id}/reading`.
  - Sampling updates publish retained config to `greenhouse/devices/{device_id}/config`.