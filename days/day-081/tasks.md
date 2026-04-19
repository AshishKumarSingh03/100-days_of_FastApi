# Day 081 - Tasks

## Task 1: Basic Dockerfile

Create Docker image:
1. Start from python:3.11-slim
2. Install dependencies
3. Copy application
4. Run with uvicorn
5. Test locally

---

## Task 2: Multi-Stage Build

Optimize image size:
1. Builder stage for deps
2. Runtime stage for app
3. Copy only needed files
4. Compare sizes

---

## Task 3: Docker Compose

Orchestrate services:
1. Define API service
2. Add PostgreSQL
3. Add Redis
4. Configure networking
5. Test together

---

## Task 4: Health Checks

Add health monitoring:
1. Container health checks
2. Application health endpoint
3. Dependency checks
4. Startup probes

---

## Task 5: Security Hardening

Secure containers:
1. Non-root user
2. Minimal base image
3. Scan for vulnerabilities
4. Read-only filesystem

---

## 🧪 Assignment

Build **Production Docker Setup**:

**Requirements:**
- Optimized Dockerfile:
  - Multi-stage build
  - <200MB final image
  - No security vulnerabilities
  - Proper layer caching
- Docker Compose:
  - All services defined
  - Health checks
  - Persistent volumes
  - Network isolation
  - Environment variables
- Development setup:
  - Hot reload support
  - Debug mode
  - Local volume mounts
  - Logging configuration
- Production setup:
  - Optimized settings
  - Resource limits
  - Restart policies
  - Secret management
- Documentation:
  - Build instructions
  - Configuration guide
  - Troubleshooting tips
  - Best practices

**Example commands:**
```bash
# Build optimized image
docker build -t fastapi-app:latest .

# Run with compose
docker-compose up -d

# Check logs
docker-compose logs -f api

# Execute in container
docker-compose exec api bash

# View stats
docker stats
```

---

## 🚀 Advanced Challenge

1. **BuildKit Features**: Use advanced build features
2. **Distroless Images**: Ultra-minimal runtime
3. **Multi-Arch**: Build for ARM and AMD64
4. **Image Signing**: Sign and verify images

**Next Day:** Kubernetes Basics
