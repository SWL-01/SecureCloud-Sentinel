# Security Hardening Roadmap

Progressive security improvements for SecureCloud Sentinel production readiness.

---

## Phase 1: API Authentication & Authorization ✅ (Implemented)

**Goal:** Protect API endpoints from unauthorized access.

| Item | Status | Description |
|------|--------|-------------|
| API Key (Guardrail) | ✅ | `X-API-Key` or `Authorization: Bearer` header |
| API Key (HITL service) | ✅ | Same key for `/api/check`, `/api/approval` |
| Admin API Key (HITL) | ✅ | Separate key for `/api/approve`, `/api/reject`, `/api/pending` |
| AUTH_DISABLED (dev) | ✅ | Optional bypass for local development |

---

## Phase 2: TLS / HTTPS ✅ (Implemented)

**Goal:** Encrypt traffic in transit.

| Item | Status | Description |
|------|--------|-------------|
| ALB + TLS termination | ✅ | HTTPS listener on 443 |
| ACM certificate | ✅ | DNS validation (when domain + Route53 set) |
| HTTP → HTTPS redirect | ✅ | 301 redirect when HTTPS enabled |

---

## Phase 3: Secrets Management

**Goal:** Stop storing secrets in plain environment variables.

| Item | Status | Description |
|------|--------|-------------|
| AWS Secrets Manager | 🔲 | API keys, Slack webhook |
| Parameter Store (SSM) | 🔲 | Non-sensitive config |
| No .env in production | 🔲 | Load from vault at runtime |

---

## Phase 4: Audit Logging & Persistence

**Goal:** Persistent audit trail for compliance and forensics.

| Item | Status | Description |
|------|--------|-------------|
| Approval store (Redis/DB) | 🔲 | Replace in-memory store |
| Structured logging | 🔲 | JSON logs → CloudWatch |
| Audit events | 🔲 | Who approved/rejected, when |
