# Security Layers

| Layer | Name | Guardrail | HITL | Description |
|-------|------|-----------|------|-------------|
| 1 | Rate Limiting | ✅ 60/min | ✅ 120/min | slowapi, per-IP |
| 2 | Input Size Limit | ✅ 10KB | ✅ 64KB | Pydantic max_length |
| 3 | Output Validation | ✅ | - | Block script, eval, etc. |
| 4 | Structured Logging | ✅ | ✅ | JSON logs, CloudWatch-ready |
| 5 | Persistent Store | - | ✅ | SQLite (HITL_DB_PATH) |

## Environment Variables

| Variable | Layer | Description |
|----------|-------|-------------|
| MAX_PROMPT_LENGTH | 2 | Guardrail prompt max (default 10240) |
| HITL_DB_PATH | 5 | SQLite path for approvals (optional) |
