"""
FastAPI application for cloud deployment demonstration
"""

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import time
import uuid
import os
import asyncio
import logging
from typing import Dict, Any, List
import boto3  # AWS SDK
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Cloud FastAPI Application",
    description="FastAPI app optimized for cloud deployment",
    version="1.0.0"
)

# CORS middleware for cloud deployment
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Cloud-specific configuration
CLOUD_PROVIDER = os.getenv("CLOUD_PROVIDER", "local")
DATABASE_URL = os.getenv("DATABASE_URL")
REDIS_URL = os.getenv("REDIS_URL")

# AWS clients (if available)
try:
    s3_client = boto3.client('s3')
    dynamodb = boto3.resource('dynamodb')
    AWS_AVAILABLE = True
except:
    AWS_AVAILABLE = False

# Azure clients (if available)
try:
    azure_credential = DefaultAzureCredential()
    keyvault_client = SecretClient(
        vault_url=os.getenv("AZURE_KEYVAULT_URL"),
        credential=azure_credential
    )
    AZURE_AVAILABLE = True
except:
    AZURE_AVAILABLE = False

# In-memory data store for demonstration
data_store: Dict[str, Any] = {}

@app.on_event("startup")
async def startup_event():
    """Application startup with cloud initialization"""
    logger.info(f"FastAPI starting up on {CLOUD_PROVIDER}")
    
    # Initialize cloud resources
    if CLOUD_PROVIDER == "aws" and AWS_AVAILABLE:
        logger.info("Initializing AWS resources")
        # Initialize DynamoDB table
        try:
            table = dynamodb.Table('fastapi-data')
            table.load()
            logger.info("DynamoDB table loaded")
        except:
            logger.warning("DynamoDB table not found, using in-memory store")
    
    elif CLOUD_PROVIDER == "azure" and AZURE_AVAILABLE:
        logger.info("Initializing Azure resources")
        # Test Key Vault access
        try:
            secret = keyvault_client.get_secret("database-url")
            logger.info("Azure Key Vault accessible")
        except:
            logger.warning("Azure Key Vault not accessible")
    
    # Initialize sample data
    for i in range(1, 11):
        data_store[f"item_{i}"] = {
            "id": i,
            "name": f"Item {i}",
            "description": f"Description for item {i}",
            "created_at": time.time(),
            "cloud_provider": CLOUD_PROVIDER
        }

@app.get("/")
async def root():
    """Root endpoint with cloud info"""
    return {
        "message": "FastAPI Cloud Application",
        "cloud_provider": CLOUD_PROVIDER,
        "instance_id": uuid.uuid4(),
        "timestamp": time.time(),
        "region": os.getenv("AWS_REGION") or os.getenv("AZURE_REGION") or "local"
    }

@app.get("/health")
async def health_check():
    """Health check for cloud load balancers"""
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "cloud_provider": CLOUD_PROVIDER,
        "database_connected": bool(DATABASE_URL),
        "redis_connected": bool(REDIS_URL)
    }

@app.get("/ready")
async def readiness_check():
    """Readiness check for Kubernetes/Cloud services"""
    checks = {
        "data_store": len(data_store) > 0,
        "aws": AWS_AVAILABLE,
        "azure": AZURE_AVAILABLE
    }
    
    all_ready = all(checks.values())
    
    if all_ready:
        return {
            "status": "ready",
            "checks": checks,
            "timestamp": time.time()
        }
    else:
        return JSONResponse(
            status_code=503,
            content={"status": "not ready", "checks": checks}
        )

@app.get("/cloud-info")
async def cloud_info():
    """Cloud provider information"""
    info = {
        "provider": CLOUD_PROVIDER,
        "available_services": {
            "aws": AWS_AVAILABLE,
            "azure": AZURE_AVAILABLE
        }
    }
    
    # Add AWS-specific info
    if CLOUD_PROVIDER == "aws" and AWS_AVAILABLE:
        try:
            # Get EC2 instance info
            ec2 = boto3.client('ec2')
            metadata = boto3.client('ec2-metadata')
            info["aws_instance"] = {
                "instance_id": metadata.get_instance_id(),
                "instance_type": metadata.get_instance_type(),
                "region": metadata.get_region()
            }
        except:
            pass
    
    # Add Azure-specific info
    elif CLOUD_PROVIDER == "azure" and AZURE_AVAILABLE:
        info["azure_info"] = {
            "keyvault_accessible": True,
            "subscription_id": os.getenv("AZURE_SUBSCRIPTION_ID")
        }
    
    return info

@app.get("/items")
async def list_items():
    """List all items"""
    return {"items": list(data_store.values())}

@app.get("/items/{item_id}")
async def get_item(item_id: int):
    """Get item by ID"""
    item_key = f"item_{item_id}"
    if item_key not in data_store:
        raise HTTPException(status_code=404, detail="Item not found")
    
    return data_store[item_key]

@app.post("/items")
async def create_item(request: Request):
    """Create new item"""
    data = await request.json()
    
    # Generate new ID
    new_id = max(int(k.split('_')[1]) for k in data_store.keys()) + 1
    item_key = f"item_{new_id}"
    
    new_item = {
        "id": new_id,
        "name": data.get("name", f"Item {new_id}"),
        "description": data.get("description", ""),
        "created_at": time.time(),
        "cloud_provider": CLOUD_PROVIDER
    }
    
    data_store[item_key] = new_item
    logger.info(f"Created item {new_id} on {CLOUD_PROVIDER}")
    
    return new_item

@app.put("/items/{item_id}")
async def update_item(item_id: int, request: Request):
    """Update existing item"""
    item_key = f"item_{item_id}"
    if item_key not in data_store:
        raise HTTPException(status_code=404, detail="Item not found")
    
    data = await request.json()
    data_store[item_key].update(data)
    data_store[item_key]["updated_at"] = time.time()
    
    logger.info(f"Updated item {item_id} on {CLOUD_PROVIDER}")
    return data_store[item_key]

@app.delete("/items/{item_id}")
async def delete_item(item_id: int):
    """Delete item"""
    item_key = f"item_{item_id}"
    if item_key not in data_store:
        raise HTTPException(status_code=404, detail="Item not found")
    
    del data_store[item_key]
    logger.info(f"Deleted item {item_id} on {CLOUD_PROVIDER}")
    
    return {"message": "Item deleted successfully"}

@app.get("/metrics")
async def metrics():
    """Application metrics for cloud monitoring"""
    import psutil
    
    return {
        "memory": psutil.virtual_memory()._asdict(),
        "cpu": psutil.cpu_percent(interval=1),
        "disk": psutil.disk_usage('/')._asdict(),
        "data_store_size": len(data_store),
        "cloud_provider": CLOUD_PROVIDER,
        "uptime": time.time()
    }

@app.get("/environment")
async def environment():
    """Environment variables (filtered for security)"""
    env_vars = {}
    
    # Include only safe environment variables
    safe_vars = [
        "CLOUD_PROVIDER", "AWS_REGION", "AZURE_REGION", 
        "ENVIRONMENT", "DEBUG", "LOG_LEVEL"
    ]
    
    for var in safe_vars:
        if var in os.environ:
            env_vars[var] = os.environ[var]
    
    return env_vars

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
