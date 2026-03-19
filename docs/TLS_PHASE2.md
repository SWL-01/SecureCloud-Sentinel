# Phase 2: TLS/HTTPS Setup

## Overview

The Terraform configuration includes:
- **ALB** with HTTP (80) listener
- **HTTPS (443)** when `domain_name` and `route53_zone_id` are provided
- **HTTP → HTTPS redirect** when ACM certificate is validated

## Quick Start (HTTP only)

```bash
terraform apply
# ALB will be available at: http://<alb_dns_name>
# Add targets (EC2/ECS) to the target group on port 8000
```

## Full HTTPS Setup

1. **Set variables** (`terraform.tfvars` or `-var`):
   ```hcl
   domain_name     = "api.yourdomain.com"
   route53_zone_id = "Z0XXXXXXXXXXXX"
   ```

2. **Apply**:
   ```bash
   terraform apply
   ```

3. **DNS**: Terraform creates ACM validation records in Route53. After validation (~5 min), HTTPS will be active.

4. **Point your domain** to the ALB:
   - Create a CNAME: `api.yourdomain.com` → `<alb_dns_name>`
   - Or use Route53 Alias record to `alb_dns_name`

## Manual ACM Validation (no Route53)

If you don't use Route53:
1. Set `domain_name` only
2. Create ACM certificate (comment out `route53_zone_id` dependency)
3. Add the CNAME validation record manually in your DNS provider
4. Create HTTPS listener after cert is validated

## Target Registration

Register your Guardrail/HITL app (port 8000) as targets:
- **ECS**: Use `aws_lb_target_group.sentinel.arn` in service definition
- **EC2**: Use `aws ec2 register-targets` or Auto Scaling group
