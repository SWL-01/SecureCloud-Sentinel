# 1. AWS provider (us-west-2 Oregon - nearest to Vancouver)
provider "aws" {
  region = "us-west-2"
}

# 2. Main VPC - isolated cloud network
resource "aws_vpc" "sentinel_vpc" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true

  tags = {
    Name = "SecureCloud-Sentinel-VPC"
  }
}

# 3. Public subnet (gateway for internet communication)
resource "aws_subnet" "public_subnet" {
  vpc_id                  = aws_vpc.sentinel_vpc.id
  cidr_block              = "10.0.1.0/24"
  map_public_ip_on_launch = true
  availability_zone       = "us-west-2a"

  tags = {
    Name = "Sentinel-Public-Subnet"
  }
}

# 3b. Second public subnet (us-west-2b) - required for ALB (min 2 AZs)
resource "aws_subnet" "public_subnet_2" {
  vpc_id                  = aws_vpc.sentinel_vpc.id
  cidr_block              = "10.0.3.0/24"
  map_public_ip_on_launch = true
  availability_zone       = "us-west-2b"

  tags = {
    Name = "Sentinel-Public-Subnet-2"
  }
}

# 4. Private subnet (AI isolation bunker - no direct external access)
resource "aws_subnet" "private_subnet" {
  vpc_id            = aws_vpc.sentinel_vpc.id
  cidr_block        = "10.0.2.0/24"
  availability_zone = "us-west-2a"

  tags = {
    Name = "Sentinel-Private-AI-Bunker"
  }
}

# ========== Security Groups (Firewalls) ==========

# 5. Public subnet firewall - web traffic only
resource "aws_security_group" "public_sg" {
  name        = "Sentinel-Public-SG"
  description = "Allow HTTP/HTTPS from internet for public subnet"
  vpc_id      = aws_vpc.sentinel_vpc.id

  # HTTP (80) - allow external web requests
  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "Allow HTTP from internet"
  }

  # HTTPS (443) - allow external web requests
  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "Allow HTTPS from internet"
  }

  # Port 8000 from ALB (for Guardrail/HITL targets)
  ingress {
    from_port       = 8000
    to_port         = 8000
    protocol        = "tcp"
    security_groups = [aws_security_group.alb_sg.id]
    description     = "Allow from ALB"
  }

  # Outbound - responses and backend communication
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
    description = "Allow all outbound"
  }

  tags = {
    Name = "Sentinel-Public-SG"
  }
}

# 6. Private subnet (AI bunker) firewall - allow access from public subnet only
resource "aws_security_group" "private_sg" {
  name        = "Sentinel-Private-AI-Bunker-SG"
  description = "Block all external access. Allow only traffic from public subnet"
  vpc_id      = aws_vpc.sentinel_vpc.id

  # Allow traffic from public subnet (10.0.1.0/24) only
  ingress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = [aws_subnet.public_subnet.cidr_block]
    description = "Allow all traffic from public subnet only"
  }

  # Outbound - internal communication and external responses (when using NAT Gateway)
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
    description = "Allow all outbound"
  }

  tags = {
    Name = "Sentinel-Private-AI-Bunker-SG"
  }
}

# ========== IAM Role & Policy for AI Agent (EC2/ECS) ==========
# Limits blast radius if the agent is compromised via prompt injection—only the designated logs bucket is accessible.

# 7. IAM Role - assumable by EC2 and ECS
resource "aws_iam_role" "openclaw_agent_role" {
  name        = "Sentinel-AIAgent-Role"
  description = "IAM role for AI agent - Least Privilege; usable by EC2 and ECS"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = [
            "ec2.amazonaws.com",
            "ecs-tasks.amazonaws.com"
          ]
        }
      }
    ]
  })

  tags = {
    Name = "Sentinel-AIAgent-Role"
  }
}

# 8. IAM Policy - Least Privilege: only securecloud-sentinel-logs bucket (s3:PutObject, s3:GetObject)
resource "aws_iam_role_policy" "openclaw_agent_policy" {
  name = "Sentinel-AIAgent-Policy"
  role = aws_iam_role.openclaw_agent_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "S3LogsBucketOnly"
        Effect   = "Allow"
        Action   = ["s3:PutObject", "s3:GetObject"]
        Resource = "arn:aws:s3:::securecloud-sentinel-logs/*"
      }
    ]
  })
}

# 9. Instance Profile - attach role to EC2 instances
resource "aws_iam_instance_profile" "openclaw_agent_profile" {
  name = "Sentinel-AIAgent-Profile"
  role = aws_iam_role.openclaw_agent_role.name

  tags = {
    Name = "Sentinel-AIAgent-Profile"
  }
}

# ========== Phase 2c: Network Completion ==========

# 10. Internet Gateway - gateway for VPC to reach the internet
resource "aws_internet_gateway" "sentinel_igw" {
  vpc_id = aws_vpc.sentinel_vpc.id

  tags = {
    Name = "Sentinel-Internet-Gateway"
  }
}

# 11. Public Route Table - route internet traffic (0.0.0.0/0) to IGW
resource "aws_route_table" "public_rt" {
  vpc_id = aws_vpc.sentinel_vpc.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.sentinel_igw.id
  }

  tags = {
    Name = "Sentinel-Public-Route-Table"
  }
}

# 12. Public Route Table Association
resource "aws_route_table_association" "public_subnet_assoc" {
  subnet_id      = aws_subnet.public_subnet.id
  route_table_id = aws_route_table.public_rt.id
}

resource "aws_route_table_association" "public_subnet_2_assoc" {
  subnet_id      = aws_subnet.public_subnet_2.id
  route_table_id = aws_route_table.public_rt.id
}

# ========== Phase 2: TLS/HTTPS (ALB + ACM) ==========

# 13. ALB Security Group - allow 80, 443 from internet
resource "aws_security_group" "alb_sg" {
  name        = "Sentinel-ALB-SG"
  description = "Allow HTTP/HTTPS to ALB"
  vpc_id      = aws_vpc.sentinel_vpc.id

  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "HTTP"
  }

  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "HTTPS"
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "Sentinel-ALB-SG" }
}

# 14. ACM Certificate (when domain_name is set)
resource "aws_acm_certificate" "sentinel" {
  count = var.domain_name != "" ? 1 : 0

  domain_name       = var.domain_name
  validation_method = "DNS"

  tags = { Name = "Sentinel-API-Cert" }

  lifecycle {
    create_before_destroy = true
  }
}

# 15. ACM DNS validation record (when Route53 zone provided)
resource "aws_route53_record" "acm_validation" {
  for_each = var.domain_name != "" && var.route53_zone_id != "" ? {
    for dvo in aws_acm_certificate.sentinel[0].domain_validation_options : dvo.domain_name => {
      name   = dvo.resource_record_name
      record = dvo.resource_record_value
      type   = dvo.resource_record_type
    }
  } : {}

  zone_id = var.route53_zone_id
  name    = each.value.name
  type    = each.value.type
  records = [each.value.record]
  ttl     = 60
}

resource "aws_acm_certificate_validation" "sentinel" {
  count = var.domain_name != "" && var.route53_zone_id != "" ? 1 : 0

  certificate_arn         = aws_acm_certificate.sentinel[0].arn
  validation_record_fqdns = [for record in aws_route53_record.acm_validation : record.fqdn]
}

# 16. Application Load Balancer
resource "aws_lb" "sentinel" {
  name               = "sentinel-alb"
  internal           = false
  load_balancer_type = "application"
  security_groups    = [aws_security_group.alb_sg.id]
  subnets            = [aws_subnet.public_subnet.id, aws_subnet.public_subnet_2.id]

  tags = { Name = "Sentinel-ALB" }
}

# 17. Target group (register EC2/ECS targets manually or via auto-scaling)
resource "aws_lb_target_group" "sentinel" {
  name        = "sentinel-tg"
  port        = 8000
  protocol    = "HTTP"
  vpc_id      = aws_vpc.sentinel_vpc.id
  target_type = "ip"

  health_check {
    path                = "/health"
    protocol            = "HTTP"
    healthy_threshold   = 2
    unhealthy_threshold = 3
    interval            = 30
  }

  tags = { Name = "Sentinel-TG" }
}

# 18. HTTP listener (always) - redirect to HTTPS when cert exists
resource "aws_lb_listener" "http" {
  load_balancer_arn = aws_lb.sentinel.arn
  port              = "80"
  protocol          = "HTTP"

  dynamic "default_action" {
    for_each = var.domain_name != "" && var.route53_zone_id != "" ? [1] : []
    content {
      type = "redirect"
      redirect {
        port        = "443"
        protocol    = "HTTPS"
        status_code = "HTTP_301"
      }
    }
  }

  dynamic "default_action" {
    for_each = var.domain_name == "" || var.route53_zone_id == "" ? [1] : []
    content {
      type             = "forward"
      target_group_arn = aws_lb_target_group.sentinel.arn
    }
  }
}

# 19. HTTPS listener (when ACM cert is validated)
resource "aws_lb_listener" "https" {
  count = var.domain_name != "" && var.route53_zone_id != "" ? 1 : 0

  load_balancer_arn = aws_lb.sentinel.arn
  port              = "443"
  protocol          = "HTTPS"
  ssl_policy        = "ELBSecurityPolicy-TLS13-1-2-2021-06"
  certificate_arn   = aws_acm_certificate_validation.sentinel[0].certificate_arn

  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.sentinel.arn
  }
}

# (Optional) NAT Gateway - for when Private Subnet AI agent needs outbound internet (e.g. OpenAI API)
# Uncomment when AI agent requires external API calls. NAT must live in Public Subnet.
#
# resource "aws_eip" "nat_eip" {
#   domain = "vpc"
#   tags = { Name = "Sentinel-NAT-EIP" }
# }
#
# resource "aws_nat_gateway" "sentinel_nat" {
#   allocation_id = aws_eip.nat_eip.id
#   subnet_id     = aws_subnet.public_subnet.id
#   tags = { Name = "Sentinel-NAT-Gateway" }
#   depends_on = [aws_internet_gateway.sentinel_igw]
# }
#
# resource "aws_route_table" "private_rt" {
#   vpc_id = aws_vpc.sentinel_vpc.id
#   route {
#     cidr_block     = "0.0.0.0/0"
#     nat_gateway_id = aws_nat_gateway.sentinel_nat.id
#   }
#   tags = { Name = "Sentinel-Private-Route-Table" }
# }
#
# resource "aws_route_table_association" "private_subnet_assoc" {
#   subnet_id      = aws_subnet.private_subnet.id
#   route_table_id = aws_route_table.private_rt.id
# }