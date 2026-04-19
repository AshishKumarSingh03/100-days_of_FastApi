# Day 084 - Tasks

## Task 1: AWS Account Setup

Configure AWS environment:
1. Create AWS account
2. Setup IAM users
3. Configure AWS CLI
4. Setup billing alerts

---

## Task 2: EC2 Deployment

Deploy to virtual machine:
1. Launch EC2 instance
2. Install Docker
3. Deploy application
4. Configure security groups

---

## Task 3: Container Services

Use ECS/EKS:
1. Create ECR repository
2. Push Docker image
3. Create ECS cluster
4. Deploy service

---

## Task 4: Managed Databases

Setup RDS:
1. Create RDS instance
2. Configure security groups
3. Run migrations
4. Connect application

---

## Task 5: Load Balancing

Add Application Load Balancer:
1. Create ALB
2. Configure target groups
3. Setup health checks
4. Add SSL certificate

---

## 🧪 Assignment

Build **AWS Production Deployment**:

**Requirements:**
- Infrastructure setup:
  - VPC with public/private subnets
  - NAT Gateway for private subnets
  - Internet Gateway
  - Route tables
- Compute layer:
  - Option A: EC2 with Auto Scaling
  - Option B: ECS Fargate tasks
  - Option C: Lambda functions
  - Health checks configured
- Data layer:
  - RDS PostgreSQL (Multi-AZ)
  - ElastiCache Redis
  - Automated backups
  - Read replicas (optional)
- Networking:
  - Application Load Balancer
  - SSL/TLS certificates
  - Custom domain
  - DNS with Route53
- Security:
  - Security groups (least privilege)
  - IAM roles and policies
  - Secrets Manager for credentials
  - WAF for API protection
- Monitoring:
  - CloudWatch metrics
  - CloudWatch logs
  - X-Ray tracing
  - Alarm configurations
- CI/CD:
  - CodePipeline or GitHub Actions
  - CodeBuild for building
  - CodeDeploy for deployments
  - Automatic rollbacks

**Example deployment commands:**
```bash
# Using AWS Copilot
copilot app init fastapi-app
copilot env init --name prod --profile default
copilot svc init --name api
copilot svc deploy --name api --env prod

# Manual ECS deployment
aws ecr get-login-password | docker login --username AWS --password-stdin <account>.dkr.ecr.us-east-1.amazonaws.com
docker build -t fastapi .
docker tag fastapi:latest <account>.dkr.ecr.us-east-1.amazonaws.com/fastapi:latest
docker push <account>.dkr.ecr.us-east-1.amazonaws.com/fastapi:latest

aws ecs update-service --cluster fastapi --service api --force-new-deployment
```

---

## 🚀 Advanced Challenge

1. **Multi-Region**: Deploy to multiple regions
2. **Disaster Recovery**: Backup and restore procedures
3. **Cost Optimization**: Spot instances, savings plans
4. **Zero-Downtime**: Blue-green or canary deployments

**Next Day:** Cloud Deployment (GCP/Azure)
