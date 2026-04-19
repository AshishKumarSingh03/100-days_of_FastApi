"""
Day 032 Solution: Containerization & Docker Integration
Demonstrates Docker containerization strategies for FastAPI applications.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import os
import platform
import sys

app = FastAPI(
    title="Containerization & Docker Integration",
    description="Docker containerization demonstration",
    version="1.0.0"
)

# Enums
class ContainerType(str, Enum):
    WEB = "web"
    WORKER = "worker"
    DATABASE = "database"
    CACHE = "cache"
    NGINX = "nginx"

class OrchestrationPlatform(str, Enum):
    DOCKER_COMPOSE = "docker_compose"
    KUBERNETES = "kubernetes"
    DOCKER_SWARM = "docker_swarm"

# Models
class ContainerInfo(BaseModel):
    name: str
    image: str
    container_type: ContainerType
    status: str
    ports: List[str] = []
    environment: Dict[str, str] = {}
    volumes: List[str] = []
    created_at: datetime

class DockerfileConfig(BaseModel):
    base_image: str
    app_directory: str = "/app"
    requirements_file: str = "requirements.txt"
    expose_port: int = 8000
    environment_variables: Dict[str, str] = {}
    health_check: Optional[str] = None

class DockerComposeConfig(BaseModel):
    version: str = "3.8"
    services: Dict[str, Any] = {}
    volumes: Dict[str, Any] = {}
    networks: Dict[str, Any] = {}

# Container Management System
class ContainerManager:
    def __init__(self):
        self.containers = {}
        self.dockerfiles = {}
        self.compose_configs = {}
        self.next_container_id = 1
    
    def create_dockerfile(self, config: DockerfileConfig) -> str:
        """Generate Dockerfile content"""
        dockerfile_content = f"""# Generated Dockerfile for FastAPI Application
FROM {config.base_image}

# Set working directory
WORKDIR {config.app_directory}

# Copy requirements file
COPY {config.requirements_file} .

# Install dependencies
RUN pip install --no-cache-dir -r {config.requirements_file}

# Copy application code
COPY . .

# Create non-root user
RUN useradd --create-home --shell /bin/bash appuser
RUN chown -R appuser:appuser {config.app_directory}
USER appuser

# Expose port
EXPOSE {config.expose_port}
"""
        
        # Add health check if specified
        if config.health_check:
            dockerfile_content += f"""
# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \\
    CMD {config.health_check}
"""
        
        dockerfile_content += f"""
# Run the application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "{config.expose_port}"]
"""
        
        dockerfile_id = f"dockerfile_{len(self.dockerfiles) + 1}"
        self.dockerfiles[dockerfile_id] = {
            "content": dockerfile_content,
            "config": config
        }
        
        return dockerfile_id
    
    def create_docker_compose(self, config: DockerComposeConfig) -> str:
        """Generate docker-compose.yml content"""
        compose_content = f"""version: '{config.version}'
services:
"""
        
        for service_name, service_config in config.services.items():
            compose_content += f"  {service_name}:\n"
            
            if "image" in service_config:
                compose_content += f"    image: {service_config['image']}\n"
            
            if "build" in service_config:
                compose_content += f"    build: {service_config['build']}\n"
            
            if "ports" in service_config:
                compose_content += "    ports:\n"
                for port in service_config["ports"]:
                    compose_content += f"      - {port}\n"
            
            if "environment" in service_config:
                compose_content += "    environment:\n"
                for key, value in service_config["environment"].items():
                    compose_content += f"      - {key}={value}\n"
            
            if "volumes" in service_config:
                compose_content += "    volumes:\n"
                for volume in service_config["volumes"]:
                    compose_content += f"      - {volume}\n"
            
            if "depends_on" in service_config:
                compose_content += "    depends_on:\n"
                for dependency in service_config["depends_on"]:
                    compose_content += f"      - {dependency}\n"
            
            if "healthcheck" in service_config:
                healthcheck = service_config["healthcheck"]
                compose_content += "    healthcheck:\n"
                if "test" in healthcheck:
                    compose_content += f"      test: {healthcheck['test']}\n"
                if "interval" in healthcheck:
                    compose_content += f"      interval: {healthcheck['interval']}\n"
                if "timeout" in healthcheck:
                    compose_content += f"      timeout: {healthcheck['timeout']}\n"
                if "retries" in healthcheck:
                    compose_content += f"      retries: {healthcheck['retries']}\n"
            
            compose_content += "\n"
        
        if config.volumes:
            compose_content += "volumes:\n"
            for volume_name, volume_config in config.volumes.items():
                compose_content += f"  {volume_name}:\n"
                if isinstance(volume_config, dict):
                    for key, value in volume_config.items():
                        compose_content += f"    {key}: {value}\n"
                compose_content += "\n"
        
        if config.networks:
            compose_content += "networks:\n"
            for network_name, network_config in config.networks.items():
                compose_content += f"  {network_name}:\n"
                if isinstance(network_config, dict):
                    for key, value in network_config.items():
                        compose_content += f"    {key}: {value}\n"
                compose_content += "\n"
        
        compose_id = f"compose_{len(self.compose_configs) + 1}"
        self.compose_configs[compose_id] = {
            "content": compose_content,
            "config": config
        }
        
        return compose_id
    
    def create_container(self, name: str, image: str, container_type: ContainerType, 
                        ports: List[str] = None, environment: Dict[str, str] = None,
                        volumes: List[str] = None) -> ContainerInfo:
        """Create a mock container"""
        container_id = f"container_{self.next_container_id:06d}"
        self.next_container_id += 1
        
        container = ContainerInfo(
            name=name,
            image=image,
            container_type=container_type,
            status="running",
            ports=ports or [],
            environment=environment or {},
            volumes=volumes or [],
            created_at=datetime.now()
        )
        
        self.containers[container_id] = container
        return container
    
    def get_container(self, container_id: str) -> Optional[ContainerInfo]:
        """Get container by ID"""
        return self.containers.get(container_id)
    
    def list_containers(self) -> List[ContainerInfo]:
        """List all containers"""
        return list(self.containers.values())
    
    def get_dockerfile(self, dockerfile_id: str) -> Optional[str]:
        """Get Dockerfile content"""
        dockerfile_data = self.dockerfiles.get(dockerfile_id)
        return dockerfile_data["content"] if dockerfile_data else None
    
    def get_compose_file(self, compose_id: str) -> Optional[str]:
        """Get docker-compose.yml content"""
        compose_data = self.compose_configs.get(compose_id)
        return compose_data["content"] if compose_data else None

# Initialize container manager
container_manager = ContainerManager()

# API Endpoints
@app.post("/docker/dockerfile", response_model=dict)
async def create_dockerfile(config: DockerfileConfig):
    """Generate Dockerfile"""
    dockerfile_id = container_manager.create_dockerfile(config)
    dockerfile_content = container_manager.get_dockerfile(dockerfile_id)
    
    return {
        "dockerfile_id": dockerfile_id,
        "content": dockerfile_content,
        "config": config.dict()
    }

@app.post("/docker/compose", response_model=dict)
async def create_docker_compose(config: DockerComposeConfig):
    """Generate docker-compose.yml"""
    compose_id = container_manager.create_docker_compose(config)
    compose_content = container_manager.get_compose_file(compose_id)
    
    return {
        "compose_id": compose_id,
        "content": compose_content,
        "config": config.dict()
    }

@app.post("/containers", response_model=ContainerInfo)
async def create_container(
    name: str,
    image: str,
    container_type: ContainerType,
    ports: List[str] = None,
    environment: Dict[str, str] = None,
    volumes: List[str] = None
):
    """Create a container"""
    container = container_manager.create_container(
        name=name,
        image=image,
        container_type=container_type,
        ports=ports,
        environment=environment,
        volumes=volumes
    )
    
    return container

@app.get("/containers", response_model=List[ContainerInfo])
async def list_containers():
    """List all containers"""
    return container_manager.list_containers()

@app.get("/containers/{container_id}", response_model=ContainerInfo)
async def get_container(container_id: str):
    """Get container by ID"""
    container = container_manager.get_container(container_id)
    if not container:
        raise HTTPException(status_code=404, detail="Container not found")
    return container

@app.get("/docker/dockerfile/{dockerfile_id}")
async def get_dockerfile(dockerfile_id: str):
    """Get Dockerfile content"""
    content = container_manager.get_dockerfile(dockerfile_id)
    if not content:
        raise HTTPException(status_code=404, detail="Dockerfile not found")
    
    return {"dockerfile_id": dockerfile_id, "content": content}

@app.get("/docker/compose/{compose_id}")
async def get_compose_file(compose_id: str):
    """Get docker-compose.yml content"""
    content = container_manager.get_compose_file(compose_id)
    if not content:
        raise HTTPException(status_code=404, detail="Compose file not found")
    
    return {"compose_id": compose_id, "content": content}

# System Information
@app.get("/system/info")
async def get_system_info():
    """Get system information"""
    return {
        "platform": platform.platform(),
        "system": platform.system(),
        "release": platform.release(),
        "version": platform.version(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "python_version": sys.version,
        "architecture": platform.architecture(),
        "environment_variables": dict(os.environ)
    }

# Demo endpoints
@app.post("/demo/create-fastapi-dockerfile")
async def create_fastapi_dockerfile():
    """Create Dockerfile for FastAPI application"""
    
    config = DockerfileConfig(
        base_image="python:3.11-slim",
        app_directory="/app",
        requirements_file="requirements.txt",
        expose_port=8000,
        environment_variables={
            "PYTHONPATH": "/app",
            "ENVIRONMENT": "production"
        },
        health_check="curl -f http://localhost:8000/health || exit 1"
    )
    
    dockerfile_id = container_manager.create_dockerfile(config)
    dockerfile_content = container_manager.get_dockerfile(dockerfile_id)
    
    return {
        "message": "FastAPI Dockerfile created",
        "dockerfile_id": dockerfile_id,
        "content": dockerfile_content,
        "usage": "Save this content as 'Dockerfile' and run 'docker build -t my-fastapi-app .'"
    }

@app.post("/demo/create-microservices-compose")
async def create_microservices_compose():
    """Create docker-compose.yml for microservices"""
    
    config = DockerComposeConfig(
        version="3.8",
        services={
            "web": {
                "build": ".",
                "ports": ["8000:8000"],
                "environment": {
                    "DATABASE_URL": "postgresql://user:password@db:5432/myapp",
                    "REDIS_URL": "redis://redis:6379"
                },
                "depends_on": ["db", "redis"],
                "volumes": ["./app:/app"],
                "healthcheck": {
                    "test": "curl -f http://localhost:8000/health || exit 1",
                    "interval": "30s",
                    "timeout": "10s",
                    "retries": 3
                }
            },
            "db": {
                "image": "postgres:15",
                "environment": {
                    "POSTGRES_DB": "myapp",
                    "POSTGRES_USER": "user",
                    "POSTGRES_PASSWORD": "password"
                },
                "volumes": ["postgres_data:/var/lib/postgresql/data"],
                "ports": ["5432:5432"]
            },
            "redis": {
                "image": "redis:7-alpine",
                "ports": ["6379:6379"],
                "volumes": ["redis_data:/data"]
            },
            "nginx": {
                "image": "nginx:alpine",
                "ports": ["80:80"],
                "volumes": ["./nginx.conf:/etc/nginx/nginx.conf"],
                "depends_on": ["web"]
            }
        },
        volumes={
            "postgres_data": {},
            "redis_data": {}
        },
        networks={
            "frontend": {},
            "backend": {}
        }
    )
    
    compose_id = container_manager.create_docker_compose(config)
    compose_content = container_manager.get_compose_file(compose_id)
    
    return {
        "message": "Microservices docker-compose.yml created",
        "compose_id": compose_id,
        "content": compose_content,
        "usage": "Save this content as 'docker-compose.yml' and run 'docker-compose up -d'"
    }

@app.post("/demo/create-sample-containers")
async def create_sample_containers():
    """Create sample containers for demonstration"""
    
    containers = []
    
    # Web container
    web_container = container_manager.create_container(
        name="fastapi-web",
        image="my-fastapi-app:latest",
        container_type=ContainerType.WEB,
        ports=["8000:8000"],
        environment={"ENV": "production"},
        volumes=["./app:/app"]
    )
    containers.append(web_container)
    
    # Database container
    db_container = container_manager.create_container(
        name="postgres-db",
        image="postgres:15",
        container_type=ContainerType.DATABASE,
        ports=["5432:5432"],
        environment={"POSTGRES_DB": "myapp"},
        volumes=["postgres_data:/var/lib/postgresql/data"]
    )
    containers.append(db_container)
    
    # Cache container
    cache_container = container_manager.create_container(
        name="redis-cache",
        image="redis:7-alpine",
        container_type=ContainerType.CACHE,
        ports=["6379:6379"],
        volumes=["redis_data:/data"]
    )
    containers.append(cache_container)
    
    # Nginx container
    nginx_container = container_manager.create_container(
        name="nginx-proxy",
        image="nginx:alpine",
        container_type=ContainerType.NGINX,
        ports=["80:80"],
        volumes=["./nginx.conf:/etc/nginx/nginx.conf"]
    )
    containers.append(nginx_container)
    
    return {
        "message": f"Created {len(containers)} sample containers",
        "containers": [container.dict() for container in containers]
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Containerization & Docker Integration",
        "container_types": [t.value for t in ContainerType],
        "orchestration_platforms": [p.value for p in OrchestrationPlatform],
        "endpoints": {
            "dockerfile": "/docker/dockerfile",
            "compose": "/docker/compose",
            "containers": {
                "create": "/containers",
                "list": "/containers",
                "get": "/containers/{container_id}"
            },
            "system": "/system/info"
        },
        "demo": {
            "fastapi_dockerfile": "/demo/create-fastapi-dockerfile",
            "microservices_compose": "/demo/create-microservices-compose",
            "sample_containers": "/demo/create-sample-containers"
        },
        "features": [
            "Dockerfile generation",
            "Docker Compose configuration",
            "Container management",
            "Multi-service orchestration",
            "Health checks",
            "Volume management",
            "Environment configuration"
        ],
        "best_practices": {
            "dockerfile": "Use multi-stage builds, non-root users, and health checks",
            "compose": "Define proper dependencies, networks, and volumes",
            "production": "Use environment variables, secrets management, and monitoring"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
