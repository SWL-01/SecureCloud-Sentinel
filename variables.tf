# Domain for ACM certificate (required for HTTPS)
# If set, creates ACM cert + HTTPS listener. Add DNS CNAME record to validate.
variable "domain_name" {
  description = "Domain name for HTTPS (e.g. api.example.com). Leave empty for HTTP only."
  type        = string
  default     = ""
}

# Optional: Route53 zone ID for automatic DNS validation of ACM cert
variable "route53_zone_id" {
  description = "Route53 hosted zone ID for ACM DNS validation. If empty, add CNAME manually."
  type        = string
  default     = ""
}
