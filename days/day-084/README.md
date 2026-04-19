# Day 084 - Cloud Deployment (AWS)

🎯 **Objective**
Deploy FastAPI applications to AWS using various services and deployment patterns.

📚 **Concepts Covered**
- EC2 deployment basics
- Elastic Beanstalk for PaaS
- ECS/Fargate for containers
- Lambda for serverless
- RDS for managed databases
- ElastiCache for Redis
- API Gateway + CloudFront
- Cost optimization strategies

## Implementation

**Docker Compose for AWS:**
```yaml
version: '3.11'

services:
  api:
    image: ${ECR_REPO_URL}:latest
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - REDIS_URL=${REDIS_URL}
      - ENVIRONMENT=production
    depends_on:
      - db
      - redis
    networks:
      - app-network

  db:
    image: postgres:15-alpine
    volumes:
      - postgres_data:/var/lib/postgresql/data
    environment:
      - POSTGRES_DB=${DB_NAME}
      - POSTGRES_USER=${DB_USER}
      - POSTGRES_PASSWORD=${DB_PASSWORD}
    networks:
      - app-network

  redis:
    image: redis:7-alpine
    command: redis-server --appendonly yes
    volumes:
      - redis_data:/data
    networks:
      - app-network

volumes:
  postgres_data:
  redis_data:

networks:
  app-network:
    driver: bridge
```

**AWS Copilot Configuration:**
```yaml
# copilot/api/manifest.yml
name: fastapi-api
type: Load Balanced Web Service

http:
  path: '/'
  healthcheck: '/health'
  target_container: api

image:
  build: Dockerfile
  port: 8000

cpu: 512
memory: 1024
count: 2

variables:
  LOG_LEVEL: INFO

secrets:
  DATABASE_URL: /prod/fastapi/database_url
  REDIS_URL: /prod/fastapi/redis_url

addons:
  aurora:
    type: Aurora Serverless v2
    engine: postgresql
    initial_db: fastapi
```

🔍 **Real-World Context**
Production deployments, auto-scaling, high availability, managed services, cost-effective scaling
