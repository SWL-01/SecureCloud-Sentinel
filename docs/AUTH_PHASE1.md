# Phase 1: API Authentication

API Key authentication for Guardrail and HITL services.

---

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `API_KEY` | Yes* | Service key for Guardrail `/api/chat`, HITL `/api/check`, `/api/approval` |
| `HITL_ADMIN_API_KEY` | Yes* | Admin key for HITL `/api/approve`, `/api/reject`, `/api/pending` |
| `AUTH_DISABLED` | No | Set to `1` for local dev (bypasses auth). **Never use in production.** |

*Not required when `AUTH_DISABLED=1`

---

## How to Authenticate

### Option 1: X-API-Key header (recommended)

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-secure-api-key-here" \
  -d '{"prompt": "What is the weather?"}'
```

### Option 2: Authorization Bearer

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer your-secure-api-key-here" \
  -d '{"prompt": "What is the weather?"}'
```

### Option 3: Query parameter (dev only, avoid in production)

```bash
curl "http://localhost:8000/api/chat?api_key=your-key" -X POST -H "Content-Type: application/json" -d '{"prompt":"hi"}'
```

---

## Endpoint Auth Matrix

| Service | Endpoint | Auth |
|---------|----------|------|
| Guardrail | `GET /health` | None |
| Guardrail | `POST /api/chat` | API_KEY |
| HITL | `GET /health` | None |
| HITL | `POST /api/check` | API_KEY |
| HITL | `GET /api/approval/{id}` | API_KEY |
| HITL | `POST /api/approve/{id}` | HITL_ADMIN_API_KEY |
| HITL | `POST /api/reject/{id}` | HITL_ADMIN_API_KEY |
| HITL | `GET /api/pending` | HITL_ADMIN_API_KEY |

---

## Local Development

```bash
export AUTH_DISABLED=1
uvicorn guardrail.main:app --reload --port 8000
```

All endpoints will accept requests without an API key.
