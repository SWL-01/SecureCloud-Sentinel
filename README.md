# 🛡️ SecureCloud Sentinel
**Agentic AI Guardrail & Secure Cloud Infrastructure Architecture**

## 📌 Project Overview
As AI agents (like OpenClaw) become increasingly autonomous, securing the cloud infrastructure that hosts them is critical. **SecureCloud Sentinel** is a robust, end-to-end DevSecOps portfolio project designed to isolate AI agents within a secure AWS environment while defending against modern AI vulnerabilities such as **Prompt Injection**.

This project demonstrates the implementation of the **Principle of Least Privilege**, **Network Isolation (VPC/Subnets)**, and a **Human-in-the-Loop (HITL)** approval workflow to ensure enterprise-grade security for Agentic AI workflows.

## 🏗️ Architecture Diagram

```
                    ┌─────────────────────────────────────────────────────────┐
                    │                      Internet                            │
                    └─────────────────────────┬───────────────────────────────┘
                                              │
                                              ▼
                    ┌─────────────────────────────────────────────────────────┐
                    │  Public Subnet (10.0.1.0/24)                             │
                    │  ┌─────────────────────────────────────────────────┐    │
                    │  │  Security Group: HTTP(80), HTTPS(443) only       │    │
                    │  │  → ALB / Proxy / Bastion (future)                │    │
                    │  └─────────────────────────────────────────────────┘    │
                    └─────────────────────────┬───────────────────────────────┘
                                              │ (internal traffic only)
                                              ▼
                    ┌─────────────────────────────────────────────────────────┐
                    │  Private Subnet - AI Bunker (10.0.2.0/24)                │
                    │  ┌─────────────────────────────────────────────────┐    │
                    │  │  Security Group: Public subnet traffic ONLY      │    │
                    │  │  → No direct internet access                     │    │
                    │  │  → AI Agents / LLM (future)                      │    │
                    │  └─────────────────────────────────────────────────┘    │
                    └─────────────────────────────────────────────────────────┘
```

## 🔑 Key Features

| Feature | Status | Description |
|---------|--------|-------------|
| **IaC with Terraform** | ✅ Implemented | Multi-tier AWS VPC with Public/Private subnet isolation |
| **Security Groups** | ✅ Implemented | Public: HTTP/HTTPS only. Private: Public subnet traffic only |
| **AI Guardrail Middleware** | 📋 Planned | Python validation layer for Prompt Injection defense |
| **Containerized AI Isolation** | 📋 Planned | Docker with non-root, Chroot/Sandbox |
| **HITL Validation** | 📋 Planned | Slack API for critical command approval |

## 🎯 Threat Model

| Threat | Mitigation |
|--------|------------|
| **Prompt Injection** | Guardrail middleware (Phase 4) |
| **Direct AI access from internet** | Network isolation + Private SG |
| **Privilege escalation** | IAM Least Privilege (Phase 2) |
| **Sensitive data exfiltration** | HITL approval for outbound transfers (Phase 5) |

## 🛠️ Tech Stack
- **Cloud Provider:** AWS (VPC, IAM, EC2/ECS, Security Groups)
- **Infrastructure as Code:** Terraform
- **AI & Logic:** Python, OpenClaw, Promptfoo (Red Teaming)
- **Monitoring & Alerting:** AWS CloudWatch, Slack API

## 📂 Project Structure

```
SecureCloud-Sentinel/
├── main.tf, variables.tf, outputs.tf
├── auth/                # Phase 1: API Key auth
├── middleware/          # Layer 4: Structured logging
├── guardrail/           # Input sanitization (Layers 1–4)
├── hitl/                # HITL + Layer 5 (persistent store)
├── docker/              # AI container configs
├── docs/                # AUTH_PHASE1, TLS_PHASE2, LAYERS
└── SECURITY_ROADMAP.md
```

## 🚀 Project Architecture & Roadmap

- [x] **Phase 1: Secure Network Foundation** (VPC, Public/Private Subnets)
- [x] **Phase 2a: Security Groups** (Public: 80/443, Private: internal only)
- [ ] **Phase 2b: IAM Roles** (Least Privilege for EC2/ECS)
- [x] **Phase 2c: Network Completion** (IGW, Route Tables)
- [x] **Phase 2 TLS** (ALB, ACM, HTTPS)
- [ ] **Phase 3: AI Containerization** (Docker, Least Privilege execution)
- [ ] **Phase 4: Guardrail Implementation** (Input sanitization & Proxy server)
- [ ] **Phase 5: HITL & Monitoring** (Slack Webhooks, CloudWatch Logs)

## ⚙️ Prerequisites

- **Terraform** >= 1.0
- **AWS CLI** v2
- **AWS Credentials** configured (`aws configure` or environment variables)

## 💻 Quick Start

1. **Clone this repository**
   ```bash
   git clone <repository-url>
   cd SecureCloud-Sentinel
   ```

2. **Configure AWS credentials**
   ```bash
   aws configure
   # Or set AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_REGION
   ```

3. **Deploy infrastructure**
   ```bash
   terraform init
   terraform plan
   terraform apply
   ```

4. **Tear down (when done)**
   ```bash
   terraform destroy
   ```

## 📝 Notes

- **Region:** Default is `us-west-2` (Oregon). Edit `main.tf` provider to change.
- **CVE-2026-25253:** Referenced as a hypothetical Prompt Injection vector; Guardrail implementation will target similar vulnerabilities.
