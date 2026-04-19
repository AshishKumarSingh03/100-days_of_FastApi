# Day 089 - Cloud Deployment (AWS / Azure)

## **Objective**
Master cloud deployment strategies for FastAPI applications on major cloud platforms with infrastructure as code, auto-scaling, and monitoring.

## **Concepts Covered**
- Cloud provider comparison
- Infrastructure as Code (Terraform/CloudFormation)
- Container orchestration (ECS/AKS)
- Serverless deployment (Lambda/Functions)
- Database services (RDS/Cosmos DB)
- CDN and global distribution
- Auto-scaling and load balancing
- Security and networking
- Cost optimization
- Monitoring and observability

## **Implementation**

### AWS Deployment

**Terraform Configuration:**
```hcl
# main.tf
provider "aws" {
  region = var.aws_region
}

# VPC Configuration
resource "aws_vpc" "main" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_hostnames = true
  enable_dns_support   = true
  
  tags = {
    Name = "fastapi-vpc"
  }
}

# ECS Cluster
resource "aws_ecs_cluster" "main" {
  name = "fastapi-cluster"
  
  setting {
    name  = "containerInsights"
    value = "enabled"
  }
}

# Task Definition
resource "aws_ecs_task_definition" "fastapi" {
  family                   = "fastapi"
  network_mode            = "awsvpc"
  requires_compatibilities = ["FARGATE"]
  cpu                     = "256"
  memory                  = "512"
  
  container_definitions = jsonencode([
    {
      name  = "fastapi"
      image = var.ecr_image_uri
      
      environment = [
        {
          name  = "DATABASE_URL"
          value = aws_db_instance.main.endpoint
        }
      ]
      
      portMappings = [
        {
          containerPort = 8000
          protocol      = "tcp"
        }
      ]
      
      logConfiguration = {
        logDriver = "awslogs"
        options = {
          awslogs-group         = aws_cloudwatch_log_group.fastapi.name
          awslogs-region        = var.aws_region
          awslogs-stream-prefix = "ecs"
        }
      }
    }
  ])
}

# Application Load Balancer
resource "aws_lb" "main" {
  name               = "fastapi-alb"
  internal           = false
  load_balancer_type = "application"
  security_groups    = [aws_security_group.alb.id]
  subnets            = aws_subnet.public[*].id
  
  enable_deletion_protection = false
}

# RDS Database
resource "aws_db_instance" "main" {
  identifier = "fastapi-db"
  
  engine         = "postgres"
  engine_version = "15.3"
  instance_class = "db.t3.micro"
  
  allocated_storage     = 20
  max_allocated_storage = 100
  storage_encrypted     = true
  
  db_name  = "fastapi"
  username = var.db_username
  password = var.db_password
  
  vpc_security_group_ids = [aws_security_group.rds.id]
  db_subnet_group_name    = aws_db_subnet_group.main.name
  
  backup_retention_period = 7
  backup_window          = "03:00-04:00"
  maintenance_window     = "sun:04:00-sun:05:00"
  
  skip_final_snapshot = true
}
```

**GitHub Actions CI/CD:**
```yaml
# .github/workflows/deploy.yml
name: Deploy FastAPI to AWS

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install pytest
    
    - name: Run tests
      run: pytest

  build-and-deploy:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Configure AWS credentials
      uses: aws-actions/configure-aws-credentials@v2
      with:
        aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
        aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
        aws-region: us-east-1
    
    - name: Login to Amazon ECR
      id: login-ecr
      uses: aws-actions/amazon-ecr-login@v1
    
    - name: Build, tag, and push image to Amazon ECR
      env:
        ECR_REGISTRY: ${{ steps.login-ecr.outputs.registry }}
        ECR_REPOSITORY: fastapi
        IMAGE_TAG: ${{ github.sha }}
      run: |
        docker build -t $ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG .
        docker push $ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG
        
    - name: Deploy to ECS
      run: |
        aws ecs update-service --cluster fastapi-cluster --service fastapi-service --force-new-deployment
```

### Azure Deployment

**Bicep Template:**
```bicep
// main.bicep
param location string = resourceGroup().location
param appName string = 'fastapi-app'

// Container App Environment
resource containerAppEnvironment 'Microsoft.App/managedEnvironments@2023-05-01' = {
  name: '${appName}-env'
  location: location
  properties: {
    appLogsConfiguration: {
      destination: 'log-analytics'
      logAnalyticsConfiguration: {
        customerId: logWorkspace.properties.customerId
        sharedKey: logWorkspace.listKeys().primarySharedKey
      }
    }
  }
}

// Container App
resource containerApp 'Microsoft.App/containerApps@2023-05-01' = {
  name: appName
  location: location
  properties: {
    managedEnvironmentId: containerAppEnvironment.id
    configuration: {
      ingress: {
        external: true
        targetPort: 8000
        allowInsecure: false
      }
      secrets: [
        {
          name: 'database-password'
          value: dbPassword
        }
      ]
    }
    template: {
      containers: [
        {
          name: 'fastapi'
          image: '${containerRegistry}.azurecr.io/fastapi:latest'
          resources: {
            cpu: json('0.5')
            memory: '1Gi'
          }
          env: [
            {
              name: 'DATABASE_URL'
              secretRef: 'database-password'
            }
          ]
        }
      ]
    }
  }
}

// PostgreSQL Database
resource postgres 'Microsoft.DBforPostgreSQL/flexibleServers@2022-12-01' = {
  name: '${appName}-db'
  location: location
  properties: {
    version: '15'
    administratorLogin: 'postgres'
    administratorLoginPassword: dbPassword
    storage: {
      storageSizeGB: 128
    }
  }
}
```

## **Real-World Context**
Enterprise cloud deployments, global applications, microservices architecture, serverless computing, managed databases, content delivery networks

## **Cloud Benefits**
- Managed infrastructure
- Auto-scaling capabilities
- Global distribution
- High availability
- Security compliance
- Cost optimization
- Monitoring and observability
