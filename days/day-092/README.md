# Day 092 - Repository Setup & Base Structure

## **Objective**
Establish the foundation for the enterprise project with proper repository structure, development environment, and CI/CD pipeline setup.

## **Repository Structure**

### Monorepo Organization
```
enterprise-erp/
|-- README.md
|-- .github/
|   |-- workflows/
|   |   |-- ci.yml
|   |   |-- deploy-staging.yml
|   |   |-- deploy-production.yml
|   |-- ISSUE_TEMPLATE/
|   |-- PULL_REQUEST_TEMPLATE.md
|-- docs/
|   |-- api/
|   |-- architecture/
|   |-- deployment/
|   |-- user-guide/
|-- scripts/
|   |-- setup.sh
|   |-- build.sh
|   |-- deploy.sh
|   |-- test.sh
|-- config/
|   |-- development/
|   |-- staging/
|   |-- production/
|-- services/
|   |-- api-gateway/
|   |-- user-management/
|   |-- crm-service/
|   |-- inventory-service/
|   |-- financial-service/
|   |-- hr-service/
|   |-- notification-service/
|   |-- analytics-service/
|   |-- audit-service/
|-- shared/
|   |-- database/
|   |-- auth/
|   |-- utils/
|   |-- models/
|   |-- middleware/
|-- infrastructure/
|   |-- terraform/
|   |-- kubernetes/
|   |-- docker/
|   |-- monitoring/
|-- tests/
|   |-- unit/
|   |-- integration/
|   |-- e2e/
|   |-- performance/
|-- tools/
|   |-- generators/
|   |-- linters/
|   |-- formatters|
```

### Service Template Structure
Each microservice follows this structure:
```
service-name/
|-- Dockerfile
|-- requirements.txt
|-- pyproject.toml
|-- README.md
|-- .env.example
|-- alembic/
|-- app/
|   |-- __init__.py
|   |-- main.py
|   |-- api/
|   |   |-- __init__.py
|   |   |-- v1/
|   |   |   |-- __init__.py
|   |   |   |-- endpoints/
|   |   |   |-- dependencies.py
|   |   |   |-- router.py
|   |-- core/
|   |   |-- config.py
|   |   |-- security.py
|   |   |-- database.py
|   |   |-- logging.py
|   |-- models/
|   |-- schemas/
|   |-- services/
|   |-- utils/
|-- tests/
|   |-- __init__.py
|   |-- conftest.py
|   |-- test_api/
|   |-- test_services/
|   |-- test_utils/
```

## **Development Environment Setup**

### Prerequisites Installation Script
```bash
#!/bin/bash
# setup.sh - Development environment setup

echo "Setting up Enterprise ERP Development Environment"

# Install system dependencies
sudo apt-get update
sudo apt-get install -y \
    python3.11 \
    python3.11-venv \
    python3-pip \
    postgresql-client \
    redis-tools \
    docker.io \
    docker-compose \
    kubectl \
    helm \
    terraform \
    nodejs \
    npm

# Install Python development tools
python3.11 -m venv venv
source venv/bin/activate

pip install --upgrade pip
pip install \
    fastapi \
    uvicorn[standard] \
    sqlalchemy \
    alembic \
    redis \
    pytest \
    pytest-asyncio \
    pytest-cov \
    black \
    isort \
    flake8 \
    mypy \
    pre-commit

# Install Node.js tools for frontend
npm install -g @openapitools/openapi-generator-cli

# Setup pre-commit hooks
pre-commit install

# Start local services
docker-compose -f docker-compose.dev.yml up -d

echo "Development environment setup complete!"
```

### Docker Compose Development
```yaml
# docker-compose.dev.yml
version: '3.8'

services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: enterprise_erp
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./scripts/init-db.sql:/docker-entrypoint-initdb.d/init.sql

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    command: redis-server --appendonly yes
    volumes:
      - redis_data:/data

  elasticsearch:
    image: elasticsearch:8.8.0
    environment:
      - discovery.type=single-node
      - xpack.security.enabled=false
    ports:
      - "9200:9200"
    volumes:
      - elasticsearch_data:/usr/share/elasticsearch/data

  kafka:
    image: confluentinc/cp-kafka:latest
    environment:
      KAFKA_ZOOKEEPER_CONNECT: zookeeper:2181
      KAFKA_ADVERTISED_LISTENERS: PLAINTEXT://localhost:9092
      KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR: 1
    ports:
      - "9092:9092"
    depends_on:
      - zookeeper

  zookeeper:
    image: confluentinc/cp-zookeeper:latest
    environment:
      ZOOKEEPER_CLIENT_PORT: 2181
      ZOOKEEPER_TICK_TIME: 2000

  minio:
    image: minio/minio
    command: server /data --console-address ":9001"
    environment:
      MINIO_ROOT_USER: minioadmin
      MINIO_ROOT_PASSWORD: minioadmin
    ports:
      - "9000:9000"
      - "9001:9001"
    volumes:
      - minio_data:/data

volumes:
  postgres_data:
  redis_data:
  elasticsearch_data:
  minio_data:
```

## **CI/CD Pipeline Setup**

### GitHub Actions Workflow
```yaml
# .github/workflows/ci.yml
name: CI Pipeline

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        pip install black isort flake8 mypy
    
    - name: Run linters
      run: |
        black --check services/
        isort --check-only services/
        flake8 services/
        mypy services/

  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        service: [user-management, crm-service, inventory-service, financial-service, hr-service]
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Start services
      run: |
        docker-compose -f docker-compose.test.yml up -d
        sleep 30
    
    - name: Install dependencies
      run: |
        cd services/${{ matrix.service }}
        pip install -r requirements.txt
        pip install pytest pytest-asyncio pytest-cov
    
    - name: Run tests
      run: |
        cd services/${{ matrix.service }}
        pytest --cov=app --cov-report=xml
    
    - name: Upload coverage
      uses: codecov/codecov-action@v3
      with:
        file: ./services/${{ matrix.service }}/coverage.xml

  security:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    
    - name: Run security scan
      uses: securecodewarrior/github-action-add-sarif@v1
      with:
        sarif-file: 'security-scan-results.sarif'
    
    - name: Dependency check
      run: |
        pip install safety
        safety check --json --output safety-report.json || true

  build:
    runs-on: ubuntu-latest
    needs: [lint, test]
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Docker Buildx
      uses: docker/setup-buildx-action@v2
    
    - name: Login to Container Registry
      uses: docker/login-action@v2
      with:
        registry: ghcr.io
        username: ${{ github.actor }}
        password: ${{ secrets.GITHUB_TOKEN }}
    
    - name: Build and push images
      run: |
        for service in services/*/; do
          if [ -f "$service/Dockerfile" ]; then
            service_name=$(basename "$service")
            docker build -t ghcr.io/${{ github.repository }}/$service_name:${{ github.sha }} "$service"
            docker push ghcr.io/${{ github.repository }}/$service_name:${{ github.sha }}
          fi
        done
```

### Pre-commit Configuration
```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/psf/black
    rev: 23.3.0
    hooks:
      - id: black
        language_version: python3.11

  - repo: https://github.com/pycqa/isort
    rev: 5.12.0
    hooks:
      - id: isort
        args: ["--profile", "black"]

  - repo: https://github.com/pycqa/flake8
    rev: 6.0.0
    hooks:
      - id: flake8
        args: [--max-line-length=88, --extend-ignore=E203]

  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.3.0
    hooks:
      - id: mypy
        additional_dependencies: [types-all]

  - repo: https://github.com/PyCQA/bandit
    rev: 1.7.5
    hooks:
      - id: bandit
        args: [-r, services/]

  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.4.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files
```

## **Configuration Management**

### Environment Configuration
```python
# shared/core/config.py
from pydantic import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Application
    APP_NAME: str
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Database
    DATABASE_URL: str
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    REDIS_POOL_SIZE: int = 10
    
    # Security
    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ALGORITHM: str = "HS256"
    
    # External Services
    KAFKA_BOOTSTRAP_SERVERS: str = "localhost:9092"
    ELASTICSEARCH_URL: str = "http://localhost:9200"
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str
    MINIO_SECRET_KEY: str
    
    # Monitoring
    SENTRY_DSN: Optional[str] = None
    PROMETHEUS_PORT: int = 8001
    
    # Multi-tenancy
    DEFAULT_TENANT_ID: str = "default"
    MAX_TENANTS: int = 10000
    
    class Config:
        env_file = ".env"

settings = Settings()
```

### Docker Configuration
```dockerfile
# shared/docker/Dockerfile.template
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user
RUN useradd --create-home --shell /bin/bash app
RUN chown -R app:app /app
USER app

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Expose port
EXPOSE 8000

# Start application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## **Database Setup**

### Database Initialization Script
```sql
-- scripts/init-db.sql
-- Create enterprise database schema

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create tenant schema
CREATE SCHEMA IF NOT EXISTS tenant_management;

-- Create shared tables
CREATE TABLE IF NOT EXISTS tenant_management.tenants (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    domain VARCHAR(255) UNIQUE NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'trial',
    plan VARCHAR(50) NOT NULL DEFAULT 'basic',
    settings JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS tenant_management.users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    tenant_id UUID REFERENCES tenant_management.tenants(id),
    username VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL DEFAULT 'employee',
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_login TIMESTAMP WITH TIME ZONE,
    UNIQUE(tenant_id, username),
    UNIQUE(tenant_id, email)
);

-- Create indexes
CREATE INDEX IF NOT EXISTS idx_users_tenant_id ON tenant_management.users(tenant_id);
CREATE INDEX IF NOT EXISTS idx_tenants_domain ON tenant_management.tenants(domain);

-- Create audit log table
CREATE TABLE IF NOT EXISTS tenant_management.audit_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    tenant_id UUID,
    user_id UUID,
    event_type VARCHAR(100) NOT NULL,
    resource_type VARCHAR(100),
    resource_id UUID,
    details JSONB DEFAULT '{}',
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_audit_logs_tenant_id ON tenant_management.audit_logs(tenant_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_created_at ON tenant_management.audit_logs(created_at);
```

## **Real-World Context**
This repository setup provides enterprise-grade development infrastructure with proper separation of concerns, automated testing, security scanning, and deployment automation.

## **Benefits**
- Consistent code quality across services
- Automated testing and security scanning
- Easy onboarding for new developers
- Scalable development workflow
- Production-ready deployment pipeline
