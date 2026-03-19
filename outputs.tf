output "alb_dns_name" {
  description = "ALB DNS name for API access"
  value       = aws_lb.sentinel.dns_name
}

output "alb_zone_id" {
  description = "ALB Zone ID for Route53 alias"
  value       = aws_lb.sentinel.zone_id
}

output "vpc_id" {
  description = "VPC ID"
  value       = aws_vpc.sentinel_vpc.id
}
