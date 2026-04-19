"""
Documentation & Deployment Guide - Day 099
Comprehensive documentation generation and deployment guide system
"""

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
import time
import logging
import json
import asyncio
import uuid
from datetime import datetime, timedelta
from enum import Enum
import yaml
import markdown
from pathlib import Path
from contextlib import asynccontextmanager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Enums
class DocumentationType(str, Enum):
    API = "api"
    USER_GUIDE = "user_guide"
    DEVELOPER = "developer"
    DEPLOYMENT = "deployment"
    ARCHITECTURE = "architecture"
    SECURITY = "security"
    MAINTENANCE = "maintenance"

class Platform(str, Enum):
    AWS = "aws"
    AZURE = "azure"
    GCP = "gcp"
    ON_PREMISE = "on_premise"

class DocumentationFormat(str, Enum):
    MARKDOWN = "markdown"
    HTML = "html"
    PDF = "pdf"
    JSON = "json"
    YAML = "yaml"

# Pydantic Models
class DocumentationBase(BaseModel):
    title: str
    doc_type: DocumentationType
    description: Optional[str] = None
    content: str
    version: str = "1.0.0"
    author: Optional[str] = None
    tags: Optional[List[str]] = None

class DocumentationCreate(DocumentationBase):
    tenant_id: str

class Documentation(DocumentationBase):
    id: str
    tenant_id: str
    created_at: datetime
    updated_at: datetime
    published_at: Optional[datetime] = None
    is_published: bool = False

class DeploymentGuideBase(BaseModel):
    platform: Platform
    title: str
    description: Optional[str] = None
    prerequisites: List[str]
    installation_steps: List[str]
    configuration_steps: List[str]
    verification_steps: List[str]
    troubleshooting_steps: List[str]

class DeploymentGuideCreate(DeploymentGuideBase):
    tenant_id: str

class DeploymentGuide(DeploymentGuideBase):
    id: str
    tenant_id: str
    created_at: datetime
    updated_at: datetime
    version: str = "1.0.0"

class TutorialBase(BaseModel):
    title: str
    description: Optional[str] = None
    difficulty: str = "beginner"  # beginner, intermediate, advanced
    estimated_time: int = 30  # minutes
    steps: List[str]
    code_examples: Optional[List[Dict[str, Any]]] = None

class TutorialCreate(TutorialBase):
    tenant_id: str

class Tutorial(TutorialBase):
    id: str
    tenant_id: str
    created_at: datetime
    updated_at: datetime
    category: Optional[str] = None

# In-memory data stores
documentation_db: Dict[str, Dict] = {}
deployment_guides_db: Dict[str, Dict] = {}
tutorials_db: Dict[str, Dict] = {}

# Documentation Service
class DocumentationService:
    def __init__(self):
        self.doc_generators = {}
        self.templates = {}
    
    async def generate_api_documentation(
        self,
        app_info: Dict[str, Any],
        output_format: DocumentationFormat = DocumentationFormat.MARKDOWN
    ) -> Dict[str, Any]:
        """Generate API documentation"""
        
        # Generate OpenAPI specification
        openapi_spec = await self._generate_openapi_spec(app_info)
        
        # Convert to requested format
        if output_format == DocumentationFormat.JSON:
            return {"content": json.dumps(openapi_spec, indent=2), "format": "json"}
        elif output_format == DocumentationFormat.YAML:
            return {"content": yaml.dump(openapi_spec, default_flow_style=False), "format": "yaml"}
        elif output_format == DocumentationFormat.MARKDOWN:
            markdown_content = await self._generate_markdown_docs(openapi_spec)
            return {"content": markdown_content, "format": "markdown"}
        elif output_format == DocumentationFormat.HTML:
            html_content = await self._generate_html_docs(openapi_spec)
            return {"content": html_content, "format": "html"}
        else:
            raise ValueError(f"Unsupported format: {output_format}")
    
    async def _generate_openapi_spec(self, app_info: Dict[str, Any]) -> Dict[str, Any]:
        """Generate OpenAPI specification"""
        
        openapi_spec = {
            "openapi": "3.0.0",
            "info": {
                "title": app_info.get("title", "Enterprise ERP API"),
                "description": app_info.get("description", "Comprehensive ERP system API"),
                "version": app_info.get("version", "1.0.0"),
                "contact": {
                    "name": "API Support",
                    "email": "api-support@company.com"
                },
                "license": {
                    "name": "MIT",
                    "url": "https://opensource.org/licenses/MIT"
                }
            },
            "servers": [
                {
                    "url": "https://api.erp.com/v1",
                    "description": "Production server"
                },
                {
                    "url": "https://staging-api.erp.com/v1",
                    "description": "Staging server"
                }
            ],
            "paths": {
                "/auth/login": {
                    "post": {
                        "summary": "User login",
                        "description": "Authenticate user and return access token",
                        "tags": ["Authentication"],
                        "requestBody": {
                            "required": True,
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "username": {"type": "string"},
                                            "password": {"type": "string"}
                                        },
                                        "required": ["username", "password"]
                                    }
                                }
                            }
                        },
                        "responses": {
                            "200": {
                                "description": "Successful login",
                                "content": {
                                    "application/json": {
                                        "schema": {
                                            "type": "object",
                                            "properties": {
                                                "access_token": {"type": "string"},
                                                "token_type": {"type": "string"},
                                                "expires_in": {"type": "integer"}
                                            }
                                        }
                                    }
                                }
                            },
                            "401": {
                                "description": "Invalid credentials"
                            }
                        }
                    }
                },
                "/customers": {
                    "get": {
                        "summary": "List customers",
                        "description": "Retrieve list of customers",
                        "tags": ["CRM"],
                        "parameters": [
                            {
                                "name": "skip",
                                "in": "query",
                                "description": "Number of records to skip",
                                "schema": {"type": "integer", "default": 0}
                            },
                            {
                                "name": "limit",
                                "in": "query",
                                "description": "Maximum number of records to return",
                                "schema": {"type": "integer", "default": 100}
                            }
                        ],
                        "responses": {
                            "200": {
                                "description": "List of customers",
                                "content": {
                                    "application/json": {
                                        "schema": {
                                            "type": "object",
                                            "properties": {
                                                "customers": {
                                                    "type": "array",
                                                    "items": {"$ref": "#/components/schemas/Customer"}
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    },
                    "post": {
                        "summary": "Create customer",
                        "description": "Create a new customer",
                        "tags": ["CRM"],
                        "requestBody": {
                            "required": True,
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/CustomerCreate"}
                                }
                            }
                        },
                        "responses": {
                            "201": {
                                "description": "Customer created successfully",
                                "content": {
                                    "application/json": {
                                        "schema": {"$ref": "#/components/schemas/Customer"}
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "components": {
                "schemas": {
                    "Customer": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "string", "format": "uuid"},
                            "name": {"type": "string"},
                            "email": {"type": "string", "format": "email"},
                            "phone": {"type": "string"},
                            "created_at": {"type": "string", "format": "date-time"}
                        }
                    },
                    "CustomerCreate": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string"},
                            "email": {"type": "string", "format": "email"},
                            "phone": {"type": "string"}
                        },
                        "required": ["name", "email"]
                    }
                },
                "securitySchemes": {
                    "BearerAuth": {
                        "type": "http",
                        "scheme": "bearer",
                        "bearerFormat": "JWT"
                    }
                }
            }
        }
        
        return openapi_spec
    
    async def _generate_markdown_docs(self, openapi_spec: Dict[str, Any]) -> str:
        """Generate Markdown documentation from OpenAPI spec"""
        
        markdown_content = f"# {openapi_spec['info']['title']}\n\n"
        markdown_content += f"{openapi_spec['info']['description']}\n\n"
        markdown_content += f"**Version:** {openapi_spec['info']['version']}\n\n"
        
        # Table of contents
        markdown_content += "## Table of Contents\n\n"
        for path, path_item in openapi_spec.get("paths", {}).items():
            for method, operation in path_item.items():
                if method.upper() in ["GET", "POST", "PUT", "DELETE", "PATCH"]:
                    summary = operation.get("summary", f"{method.upper()} {path}")
                    markdown_content += f"- [{summary}](#{summary.lower().replace(' ', '-')})\n"
        
        markdown_content += "\n## API Endpoints\n\n"
        
        # Generate endpoint documentation
        for path, path_item in openapi_spec.get("paths", {}).items():
            markdown_content += f"### {path}\n\n"
            
            for method, operation in path_item.items():
                if method.upper() in ["GET", "POST", "PUT", "DELETE", "PATCH"]:
                    markdown_content += f"#### {method.upper()} {path}\n\n"
                    markdown_content += f"**Summary:** {operation.get('summary', 'No summary')}\n\n"
                    markdown_content += f"**Description:** {operation.get('description', 'No description')}\n\n"
                    
                    # Parameters
                    if "parameters" in operation:
                        markdown_content += "**Parameters:**\n\n"
                        for param in operation["parameters"]:
                            required = "Required" if param.get("required", False) else "Optional"
                            markdown_content += f"- **{param['name']}** ({param.get('in', 'query')}) - {required}\n"
                            markdown_content += f"  - Type: {param.get('schema', {}).get('type', 'string')}\n"
                            markdown_content += f"  - Description: {param.get('description', 'No description')}\n"
                        markdown_content += "\n"
                    
                    # Request body
                    if "requestBody" in operation:
                        markdown_content += "**Request Body:**\n\n"
                        content = operation["requestBody"].get("content", {})
                        for media_type, schema in content.items():
                            markdown_content += f"**{media_type}:**\n"
                            markdown_content += f"```json\n{json.dumps(schema.get('schema', {}), indent=2)}\n```\n\n"
                    
                    # Responses
                    if "responses" in operation:
                        markdown_content += "**Responses:**\n\n"
                        for status_code, response in operation["responses"].items():
                            markdown_content += f"**{status_code}** - {response.get('description', 'No description')}\n"
                            if "content" in response:
                                content = response["content"]
                                for media_type, schema in content.items():
                                    markdown_content += f"```json\n{json.dumps(schema.get('schema', {}), indent=2)}\n```\n\n"
        
        return markdown_content
    
    async def _generate_html_docs(self, openapi_spec: Dict[str, Any]) -> str:
        """Generate HTML documentation from OpenAPI spec"""
        
        html_template = """
<!DOCTYPE html>
<html>
<head>
    <title>{title}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        .endpoint {{ margin-bottom: 30px; padding: 20px; border: 1px solid #ddd; }}
        .method {{ font-weight: bold; color: #0066cc; }}
        .path {{ font-family: monospace; background: #f5f5f5; padding: 5px; }}
        .params {{ margin: 10px 0; }}
        .param {{ margin: 5px 0; }}
        .required {{ color: #cc0000; }}
        .optional {{ color: #006600; }}
    </style>
</head>
<body>
    <h1>{title}</h1>
    <p>{description}</p>
    <p><strong>Version:</strong> {version}</p>
    
    <h2>API Endpoints</h2>
    {endpoints}
</body>
</html>
        """
        
        endpoints_html = ""
        for path, path_item in openapi_spec.get("paths", {}).items():
            endpoints_html += f'<div class="endpoint">\n'
            endpoints_html += f'<h3><span class="path">{path}</span></h3>\n'
            
            for method, operation in path_item.items():
                if method.upper() in ["GET", "POST", "PUT", "DELETE", "PATCH"]:
                    endpoints_html += f'<h4><span class="method">{method.upper()}</span></h4>\n'
                    endpoints_html += f'<p><strong>Summary:</strong> {operation.get("summary", "No summary")}</p>\n'
                    endpoints_html += f'<p><strong>Description:</strong> {operation.get("description", "No description")}</p>\n'
                    
                    # Parameters
                    if "parameters" in operation:
                        endpoints_html += '<div class="params"><strong>Parameters:</strong>\n'
                        for param in operation["parameters"]:
                            required_class = "required" if param.get("required", False) else "optional"
                            endpoints_html += f'<div class="param">'
                            endpoints_html += f'<strong>{param["name"]}</strong> ({param.get("in", "query")}) - <span class="{required_class}">{required_class.title()}</span><br>'
                            endpoints_html += f'Type: {param.get("schema", {}).get("type", "string")}<br>'
                            endpoints_html += f'Description: {param.get("description", "No description")}'
                            endpoints_html += '</div>\n'
                        endpoints_html += '</div>\n'
            
            endpoints_html += '</div>\n'
        
        return html_template.format(
            title=openapi_spec["info"]["title"],
            description=openapi_spec["info"]["description"],
            version=openapi_spec["info"]["version"],
            endpoints=endpoints_html
        )
    
    async def generate_deployment_guide(
        self,
        platform: Platform,
        guide_data: DeploymentGuideCreate
    ) -> Dict[str, Any]:
        """Generate platform-specific deployment guide"""
        
        # Get platform-specific content
        platform_content = await self._get_platform_content(platform)
        
        # Generate guide content
        guide_content = f"# {guide_data.title} - {platform.value.title()} Deployment\n\n"
        guide_content += f"{guide_data.description}\n\n"
        
        guide_content += "## Prerequisites\n\n"
        for prereq in guide_data.prerequisites:
            guide_content += f"- {prereq}\n"
        guide_content += "\n"
        
        guide_content += "## Installation Steps\n\n"
        for i, step in enumerate(guide_data.installation_steps, 1):
            guide_content += f"{i}. {step}\n"
        guide_content += "\n"
        
        guide_content += "## Configuration\n\n"
        for i, step in enumerate(guide_data.configuration_steps, 1):
            guide_content += f"{i}. {step}\n"
        guide_content += "\n"
        
        guide_content += "## Deployment\n\n"
        for i, step in enumerate(platform_content["deployment_steps"], 1):
            guide_content += f"{i}. {step}\n"
        guide_content += "\n"
        
        guide_content += "## Verification\n\n"
        for i, step in enumerate(guide_data.verification_steps, 1):
            guide_content += f"{i}. {step}\n"
        guide_content += "\n"
        
        guide_content += "## Troubleshooting\n\n"
        for i, step in enumerate(guide_data.troubleshooting_steps, 1):
            guide_content += f"{i}. {step}\n"
        
        return {
            "content": guide_content,
            "platform": platform,
            "format": "markdown"
        }
    
    async def _get_platform_content(self, platform: Platform) -> Dict[str, Any]:
        """Get platform-specific deployment content"""
        
        platform_configs = {
            Platform.AWS: {
                "deployment_steps": [
                    "Configure AWS CLI: `aws configure`",
                    "Create EKS cluster: `eksctl create cluster`",
                    "Set up kubectl: `aws eks update-kubeconfig`",
                    "Deploy application: `kubectl apply -f k8s/`",
                    "Configure ingress: `kubectl apply -f ingress/`"
                ],
                "prerequisites": [
                    "AWS CLI installed",
                    "kubectl installed",
                    "eksctl installed",
                    "Docker installed",
                    "Valid AWS credentials"
                ]
            },
            Platform.AZURE: {
                "deployment_steps": [
                    "Configure Azure CLI: `az login`",
                    "Create AKS cluster: `az aks create`",
                    "Set up kubectl: `az aks get-credentials`",
                    "Deploy application: `kubectl apply -f k8s/`",
                    "Configure ingress: `kubectl apply -f ingress/`"
                ],
                "prerequisites": [
                    "Azure CLI installed",
                    "kubectl installed",
                    "Docker installed",
                    "Valid Azure subscription"
                ]
            },
            Platform.GCP: {
                "deployment_steps": [
                    "Configure gcloud CLI: `gcloud auth login`",
                    "Create GKE cluster: `gcloud container clusters create`",
                    "Set up kubectl: `gcloud container clusters get-credentials`",
                    "Deploy application: `kubectl apply -f k8s/`",
                    "Configure ingress: `kubectl apply -f ingress/`"
                ],
                "prerequisites": [
                    "gcloud CLI installed",
                    "kubectl installed",
                    "Docker installed",
                    "Valid GCP project"
                ]
            },
            Platform.ON_PREMISE: {
                "deployment_steps": [
                    "Install Docker and Docker Compose",
                    "Configure environment variables",
                    "Build application images: `docker-compose build`",
                    "Start services: `docker-compose up -d`",
                    "Verify deployment: `curl http://localhost:8000/health`"
                ],
                "prerequisites": [
                    "Docker installed",
                    "Docker Compose installed",
                    "Sufficient disk space",
                    "Network access"
                ]
            }
        }
        
        return platform_configs.get(platform, {})
    
    async def generate_user_guide(
        self,
        guide_data: Dict[str, Any],
        output_format: DocumentationFormat = DocumentationFormat.MARKDOWN
    ) -> Dict[str, Any]:
        """Generate user guide"""
        
        guide_content = f"# {guide_data['title']}\n\n"
        guide_content += f"{guide_data.get('description', '')}\n\n"
        
        # Getting started section
        guide_content += "## Getting Started\n\n"
        guide_content += guide_data.get('getting_started', '') + "\n\n"
        
        # Features section
        if 'features' in guide_data:
            guide_content += "## Features\n\n"
            for feature in guide_data['features']:
                guide_content += f"- {feature}\n"
            guide_content += "\n"
        
        # How-to sections
        if 'how_to_sections' in guide_data:
            for section in guide_data['how_to_sections']:
                guide_content += f"## {section['title']}\n\n"
                for step in section['steps']:
                    guide_content += f"{step}\n\n"
        
        # FAQ section
        if 'faq' in guide_data:
            guide_content += "## Frequently Asked Questions\n\n"
            for qa in guide_data['faq']:
                guide_content += f"**Q: {qa['question']}**\n\n"
                guide_content += f"A: {qa['answer']}\n\n"
        
        # Support section
        guide_content += "## Support\n\n"
        guide_content += guide_data.get('support_info', 'For support, contact support@company.com')
        
        return {
            "content": guide_content,
            "format": output_format.value
        }

# Initialize documentation service
doc_service = DocumentationService()

# FastAPI app
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Documentation & Deployment Guide Service")
    await initialize_sample_data()
    yield
    logger.info("Shutting down Documentation & Deployment Guide Service")

app = FastAPI(
    title="Documentation & Deployment Guide Service",
    description="Comprehensive documentation generation and deployment guide system",
    version="1.0.0",
    lifespan=lifespan
)

# Initialize sample data
async def initialize_sample_data():
    """Initialize sample documentation data"""
    tenant_id = str(uuid.uuid4())
    
    # Sample API documentation
    api_doc_id = str(uuid.uuid4())
    app_info = {
        "title": "Enterprise ERP API",
        "description": "Comprehensive ERP system API documentation",
        "version": "1.0.0"
    }
    
    api_doc_content = await doc_service.generate_api_documentation(app_info)
    
    documentation_db[api_doc_id] = {
        "id": api_doc_id,
        "tenant_id": tenant_id,
        "title": "Enterprise ERP API Documentation",
        "doc_type": DocumentationType.API,
        "description": "Complete API reference documentation",
        "content": api_doc_content["content"],
        "version": "1.0.0",
        "author": "API Team",
        "tags": ["api", "reference", "endpoints"],
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
        "is_published": True,
        "published_at": datetime.now()
    }
    
    # Sample deployment guide
    deployment_guide_id = str(uuid.uuid4())
    deployment_guide_data = DeploymentGuideCreate(
        tenant_id=tenant_id,
        platform=Platform.AWS,
        title="AWS Deployment Guide",
        description="Complete guide for deploying ERP system on AWS",
        prerequisites=[
            "AWS CLI installed and configured",
            "kubectl installed",
            "Docker installed",
            "Valid AWS credentials"
        ],
        installation_steps=[
            "Clone the repository",
            "Configure environment variables",
            "Build Docker images",
            "Push to ECR"
        ],
        configuration_steps=[
            "Update configuration files",
            "Set up database connection",
            "Configure environment variables"
        ],
        verification_steps=[
            "Check pod status",
            "Verify service endpoints",
            "Run health checks"
        ],
        troubleshooting_steps=[
            "Check pod logs",
            "Verify security groups",
            "Check resource quotas"
        ]
    )
    
    deployment_guide_content = await doc_service.generate_deployment_guide(
        Platform.AWS,
        deployment_guide_data
    )
    
    deployment_guides_db[deployment_guide_id] = {
        "id": deployment_guide_id,
        "tenant_id": tenant_id,
        "platform": Platform.AWS,
        "title": deployment_guide_data.title,
        "description": deployment_guide_data.description,
        "prerequisites": deployment_guide_data.prerequisites,
        "installation_steps": deployment_guide_data.installation_steps,
        "configuration_steps": deployment_guide_data.configuration_steps,
        "verification_steps": deployment_guide_data.verification_steps,
        "troubleshooting_steps": deployment_guide_data.troubleshooting_steps,
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
        "version": "1.0.0"
    }
    
    # Sample tutorial
    tutorial_id = str(uuid.uuid4())
    tutorial_data = TutorialCreate(
        tenant_id=tenant_id,
        title="Getting Started with Customer Management",
        description="Learn how to manage customers in the ERP system",
        difficulty="beginner",
        estimated_time=30,
        steps=[
            "Log in to the ERP system",
            "Navigate to the CRM module",
            "Click on 'Customers' tab",
            "Click 'Add New Customer'",
            "Fill in customer information",
            "Save the customer",
            "Verify customer creation"
        ],
        code_examples=[
            {
                "language": "python",
                "description": "Create customer using API",
                "code": """
import requests

# Create customer
customer_data = {
    "name": "Acme Corporation",
    "email": "contact@acme.com",
    "phone": "+1-555-0123"
}

response = requests.post(
    "https://api.erp.com/v1/customers",
    json=customer_data,
    headers={"Authorization": "Bearer YOUR_TOKEN"}
)

if response.status_code == 201:
    print("Customer created successfully!")
else:
    print(f"Error: {response.text}")
                """
            }
        ]
    )
    
    tutorials_db[tutorial_id] = {
        "id": tutorial_id,
        "tenant_id": tenant_id,
        "title": tutorial_data.title,
        "description": tutorial_data.description,
        "difficulty": tutorial_data.difficulty,
        "estimated_time": tutorial_data.estimated_time,
        "steps": tutorial_data.steps,
        "code_examples": tutorial_data.code_examples,
        "category": "getting_started",
        "created_at": datetime.now(),
        "updated_at": datetime.now()
    }

# API Endpoints

@app.get("/")
async def root():
    """Documentation service overview"""
    return {
        "service": "Documentation & Deployment Guide Service",
        "version": "1.0.0",
        "capabilities": [
            "API documentation generation",
            "User guide creation",
            "Deployment guide generation",
            "Tutorial creation",
            "Multiple output formats",
            "Platform-specific guides"
        ],
        "timestamp": datetime.now()
    }

@app.get("/health")
async def health_check():
    """Documentation service health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.now(),
        "documentation_count": len(documentation_db),
        "deployment_guides": len(deployment_guides_db),
        "tutorials": len(tutorials_db)
    }

@app.post("/documentation", response_model=Documentation)
async def create_documentation(doc_data: DocumentationCreate):
    """Create new documentation"""
    doc_id = str(uuid.uuid4())
    documentation = {
        "id": doc_id,
        "tenant_id": doc_data.tenant_id,
        "title": doc_data.title,
        "doc_type": doc_data.doc_type,
        "description": doc_data.description,
        "content": doc_data.content,
        "version": doc_data.version,
        "author": doc_data.author,
        "tags": doc_data.tags,
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
        "is_published": False
    }
    
    documentation_db[doc_id] = documentation
    logger.info(f"Documentation created: {doc_data.title}")
    
    return Documentation(**documentation)

@app.get("/documentation")
async def list_documentation(
    tenant_id: str = Query(...),
    doc_type: Optional[DocumentationType] = None,
    is_published: Optional[bool] = None
):
    """List documentation"""
    docs = [
        Documentation(**doc)
        for doc in documentation_db.values()
        if doc["tenant_id"] == tenant_id
    ]
    
    # Apply filters
    if doc_type:
        docs = [d for d in docs if d.doc_type == doc_type]
    
    if is_published is not None:
        docs = [d for d in docs if d.is_published == is_published]
    
    return {"documentation": docs}

@app.post("/documentation/api")
async def generate_api_docs(
    app_info: Dict[str, Any],
    output_format: DocumentationFormat = DocumentationFormat.MARKDOWN
):
    """Generate API documentation"""
    result = await doc_service.generate_api_documentation(app_info, output_format)
    return result

@app.post("/deployment-guides", response_model=DeploymentGuide)
async def create_deployment_guide(guide_data: DeploymentGuideCreate):
    """Create deployment guide"""
    guide_id = str(uuid.uuid4())
    guide = {
        "id": guide_id,
        "tenant_id": guide_data.tenant_id,
        "platform": guide_data.platform,
        "title": guide_data.title,
        "description": guide_data.description,
        "prerequisites": guide_data.prerequisites,
        "installation_steps": guide_data.installation_steps,
        "configuration_steps": guide_data.configuration_steps,
        "verification_steps": guide_data.verification_steps,
        "troubleshooting_steps": guide_data.troubleshooting_steps,
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
        "version": "1.0.0"
    }
    
    deployment_guides_db[guide_id] = guide
    logger.info(f"Deployment guide created: {guide_data.title} for {guide_data.platform}")
    
    return DeploymentGuide(**guide)

@app.get("/deployment-guides")
async def list_deployment_guides(
    tenant_id: str = Query(...),
    platform: Optional[Platform] = None
):
    """List deployment guides"""
    guides = [
        DeploymentGuide(**guide)
        for guide in deployment_guides_db.values()
        if guide["tenant_id"] == tenant_id
    ]
    
    if platform:
        guides = [g for g in guides if g.platform == platform]
    
    return {"deployment_guides": guides}

@app.post("/tutorials", response_model=Tutorial)
async def create_tutorial(tutorial_data: TutorialCreate):
    """Create tutorial"""
    tutorial_id = str(uuid.uuid4())
    tutorial = {
        "id": tutorial_id,
        "tenant_id": tutorial_data.tenant_id,
        "title": tutorial_data.title,
        "description": tutorial_data.description,
        "difficulty": tutorial_data.difficulty,
        "estimated_time": tutorial_data.estimated_time,
        "steps": tutorial_data.steps,
        "code_examples": tutorial_data.code_examples,
        "category": tutorial_data.category,
        "created_at": datetime.now(),
        "updated_at": datetime.now()
    }
    
    tutorials_db[tutorial_id] = tutorial
    logger.info(f"Tutorial created: {tutorial_data.title}")
    
    return Tutorial(**tutorial)

@app.get("/tutorials")
async def list_tutorials(
    tenant_id: str = Query(...),
    category: Optional[str] = None,
    difficulty: Optional[str] = None
):
    """List tutorials"""
    tutorials = [
        Tutorial(**tutorial)
        for tutorial in tutorials_db.values()
        if tutorial["tenant_id"] == tenant_id
    ]
    
    # Apply filters
    if category:
        tutorials = [t for t in tutorials if t.category == category]
    
    if difficulty:
        tutorials = [t for t in tutorials if t.difficulty == difficulty]
    
    return {"tutorials": tutorials}

@app.get("/documentation/search")
async def search_documentation(
    tenant_id: str = Query(...),
    query: str = Query(...),
    doc_type: Optional[DocumentationType] = None
):
    """Search documentation"""
    
    # Simple text search implementation
    results = []
    query_lower = query.lower()
    
    for doc in documentation_db.values():
        if doc["tenant_id"] != tenant_id:
            continue
        
        if doc_type and doc["doc_type"] != doc_type:
            continue
        
        # Search in title, description, and content
        searchable_text = f"{doc['title']} {doc.get('description', '')} {doc['content']}".lower()
        
        if query_lower in searchable_text:
            # Calculate relevance score (simple implementation)
            score = 0
            if query_lower in doc["title"].lower():
                score += 10
            if query_lower in doc.get("description", "").lower():
                score += 5
            if query_lower in doc["content"].lower():
                score += 1
            
            results.append({
                "id": doc["id"],
                "title": doc["title"],
                "doc_type": doc["doc_type"],
                "description": doc.get("description", ""),
                "relevance_score": score
            })
    
    # Sort by relevance score
    results.sort(key=lambda x: x["relevance_score"], reverse=True)
    
    return {"search_results": results[:20]}  # Limit to 20 results

@app.get("/documentation/analytics")
async def get_documentation_analytics(tenant_id: str = Query(...)):
    """Get documentation analytics"""
    
    # Get documentation for tenant
    tenant_docs = [
        doc for doc in documentation_db.values()
        if doc["tenant_id"] == tenant_id
    ]
    
    # Calculate analytics
    doc_types = {}
    for doc in tenant_docs:
        doc_type = doc["doc_type"]
        doc_types[doc_type] = doc_types.get(doc_type, 0) + 1
    
    published_docs = [doc for doc in tenant_docs if doc["is_published"]]
    total_views = sum(doc.get("view_count", 0) for doc in tenant_docs)
    
    return {
        "tenant_id": tenant_id,
        "total_documents": len(tenant_docs),
        "published_documents": len(published_docs),
        "by_type": doc_types,
        "total_views": total_views,
        "most_viewed": sorted(
            [doc for doc in tenant_docs if doc.get("view_count", 0) > 0],
            key=lambda x: x.get("view_count", 0),
            reverse=True
        )[:5],
        "timestamp": datetime.now()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
