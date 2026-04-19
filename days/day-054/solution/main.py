"""
Day 054 Solution: Advanced API Documentation
Demonstrates comprehensive API documentation strategies and automated documentation generation.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio

app = FastAPI(
    title="Advanced API Documentation",
    description="Comprehensive API documentation strategies and automated documentation generation demonstration",
    version="1.0.0"
)

# Enums
class DocumentationType(str, Enum):
    OPENAPI = "openapi"
    SWAGGER = "swagger"
    REDOC = "redoc"
    POSTMAN = "postman"
    RAML = "raml"
    API_BLUEPRINT = "api_blueprint"

class DocumentationFormat(str, Enum):
    JSON = "json"
    YAML = "yaml"
    HTML = "html"
    MARKDOWN = "markdown"

class ExampleType(str, Enum):
    REQUEST = "request"
    RESPONSE = "response"
    ERROR = "error"
    AUTHENTICATION = "authentication"

# Models
class APIEndpoint(BaseModel):
    path: str
    method: str
    summary: str
    description: str
    parameters: List[Dict[str, Any]] = []
    request_body: Optional[Dict[str, Any]] = None
    responses: Dict[str, Dict[str, Any]] = {}
    tags: List[str] = []
    security: List[Dict[str, Any]] = []
    deprecated: bool = False

class DocumentationExample(BaseModel):
    id: str
    endpoint_path: str
    method: str
    example_type: ExampleType
    title: str
    description: str
    content: Dict[str, Any]
    headers: Dict[str, str] = {}
    created_at: datetime = Field(default_factory=datetime.now)

class DocumentationSection(BaseModel):
    id: str
    title: str
    content: str
    order: int
    subsections: List[str] = []
    examples: List[str] = []

class APIDocumentation(BaseModel):
    id: str
    title: str
    version: str
    description: str
    base_url: str
    sections: List[str] = []
    examples: List[str] = []
    generated_at: datetime = Field(default_factory=datetime.now)
    format: DocumentationFormat = DocumentationFormat.JSON

# Documentation Generator
class DocumentationGenerator:
    def __init__(self):
        self.endpoints = {}
        self.examples = {}
        self.sections = {}
        self.documentations = {}
        self.next_example_id = 1
        self.next_section_id = 1
        self.next_doc_id = 1
    
    def register_endpoint(self, path: str, method: str, summary: str, description: str,
                         parameters: List[Dict[str, Any]] = None, request_body: Dict[str, Any] = None,
                         responses: Dict[str, Dict[str, Any]] = None, tags: List[str] = None,
                         security: List[Dict[str, Any]] = None, deprecated: bool = False) -> str:
        """Register API endpoint for documentation"""
        endpoint_key = f"{method.upper()}:{path}"
        
        endpoint = APIEndpoint(
            path=path,
            method=method.upper(),
            summary=summary,
            description=description,
            parameters=parameters or [],
            request_body=request_body,
            responses=responses or {},
            tags=tags or [],
            security=security or [],
            deprecated=deprecated
        )
        
        self.endpoints[endpoint_key] = endpoint
        return endpoint_key
    
    def add_example(self, endpoint_path: str, method: str, example_type: ExampleType,
                   title: str, description: str, content: Dict[str, Any],
                   headers: Dict[str, str] = None) -> str:
        """Add documentation example"""
        example_id = f"example_{self.next_example_id:06d}"
        self.next_example_id += 1
        
        example = DocumentationExample(
            id=example_id,
            endpoint_path=endpoint_path,
            method=method.upper(),
            example_type=example_type,
            title=title,
            description=description,
            content=content,
            headers=headers or {}
        )
        
        self.examples[example_id] = example
        return example_id
    
    def add_section(self, title: str, content: str, order: int = 0) -> str:
        """Add documentation section"""
        section_id = f"section_{self.next_section_id:06d}"
        self.next_section_id += 1
        
        section = DocumentationSection(
            id=section_id,
            title=title,
            content=content,
            order=order
        )
        
        self.sections[section_id] = section
        return section_id
    
    def generate_openapi_spec(self) -> Dict[str, Any]:
        """Generate OpenAPI specification"""
        spec = {
            "openapi": "3.0.0",
            "info": {
                "title": "API Documentation",
                "version": "1.0.0",
                "description": "Comprehensive API documentation with examples"
            },
            "servers": [
                {"url": "https://api.example.com/v1", "description": "Production server"},
                {"url": "https://staging-api.example.com/v1", "description": "Staging server"}
            ],
            "paths": {},
            "components": {
                "schemas": {},
                "securitySchemes": {},
                "examples": {}
            },
            "tags": []
        }
        
        # Add endpoints
        for endpoint_key, endpoint in self.endpoints.items():
            path = endpoint.path
            method = endpoint.method.lower()
            
            if path not in spec["paths"]:
                spec["paths"][path] = {}
            
            endpoint_spec = {
                "summary": endpoint.summary,
                "description": endpoint.description,
                "tags": endpoint.tags,
                "parameters": endpoint.parameters,
                "responses": endpoint.responses
            }
            
            if endpoint.request_body:
                endpoint_spec["requestBody"] = endpoint.request_body
            
            if endpoint.security:
                endpoint_spec["security"] = endpoint.security
            
            if endpoint.deprecated:
                endpoint_spec["deprecated"] = True
            
            spec["paths"][path][method] = endpoint_spec
        
        # Add examples
        for example_id, example in self.examples.items():
            example_key = f"{example.method}_{example.endpoint_path.replace('/', '_')}"
            spec["components"]["examples"][example_key] = {
                "summary": example.title,
                "description": example.description,
                "value": example.content
            }
        
        return spec
    
    def generate_swagger_ui_data(self) -> Dict[str, Any]:
        """Generate Swagger UI specific data"""
        openapi_spec = self.generate_openapi_spec()
        
        swagger_data = {
            "spec": openapi_spec,
            "config": {
                "dom_id": "#swagger-ui",
                "deepLinking": True,
                "presets": [
                    "SwaggerUIBundle.presets.apis",
                    "SwaggerUIStandalonePreset"
                ],
                "plugins": [
                    "SwaggerUIBundle.plugins.DownloadUrl"
                ],
                "layout": "StandaloneLayout",
                "defaultModelsExpandDepth": 2,
                "defaultModelExpandDepth": 2
            }
        }
        
        return swagger_data
    
    def generate_postman_collection(self) -> Dict[str, Any]:
        """Generate Postman collection"""
        collection = {
            "info": {
                "name": "API Documentation Collection",
                "description": "Generated API documentation collection",
                "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
            },
            "item": [],
            "variable": [
                {
                    "key": "baseUrl",
                    "value": "https://api.example.com/v1",
                    "type": "string"
                }
            ]
        }
        
        # Group endpoints by tags
        tag_groups = {}
        for endpoint in self.endpoints.values():
            for tag in endpoint.tags:
                if tag not in tag_groups:
                    tag_groups[tag] = []
                tag_groups[tag].append(endpoint)
        
        # Create items for each tag group
        for tag, endpoints in tag_groups.items():
            tag_item = {
                "name": tag,
                "item": []
            }
            
            for endpoint in endpoints:
                request_item = {
                    "name": endpoint.summary,
                    "request": {
                        "method": endpoint.method,
                        "header": [],
                        "url": {
                            "raw": "{{baseUrl}}{endpoint.path}",
                            "host": ["{{baseUrl}}"],
                            "path": endpoint.path.lstrip("/").split("/")
                        }
                    }
                }
                
                # Add headers
                for header_name, header_value in self._get_example_headers(endpoint).items():
                    request_item["request"]["header"].append({
                        "key": header_name,
                        "value": header_value
                    })
                
                # Add request body if present
                if endpoint.request_body:
                    example_content = self._get_example_content(endpoint.path, endpoint.method, ExampleType.REQUEST)
                    if example_content:
                        request_item["request"]["body"] = {
                            "mode": "raw",
                            "raw": str(example_content),
                            "options": {
                                "raw": {
                                    "language": "json"
                                }
                            }
                        }
                
                tag_item["item"].append(request_item)
            
            collection["item"].append(tag_item)
        
        return collection
    
    def _get_example_headers(self, endpoint: APIEndpoint) -> Dict[str, str]:
        """Get example headers for endpoint"""
        headers = {}
        
        # Add common headers
        headers["Content-Type"] = "application/json"
        headers["Accept"] = "application/json"
        
        # Add authentication headers if required
        if endpoint.security:
            headers["Authorization"] = "Bearer your-token-here"
        
        return headers
    
    def _get_example_content(self, path: str, method: str, example_type: ExampleType) -> Optional[Dict[str, Any]]:
        """Get example content for endpoint"""
        for example in self.examples.values():
            if (example.endpoint_path == path and 
                example.method == method.upper() and 
                example.example_type == example_type):
                return example.content
        
        return None
    
    def generate_markdown_docs(self) -> str:
        """Generate Markdown documentation"""
        md_content = []
        
        # Title and description
        md_content.append("# API Documentation")
        md_content.append("")
        md_content.append("Comprehensive API documentation with examples and usage guides.")
        md_content.append("")
        
        # Table of contents
        md_content.append("## Table of Contents")
        md_content.append("")
        for section_id, section in sorted(self.sections.items(), key=lambda x: x[1].order):
            md_content.append(f"- [{section.title}](#{section.title.lower().replace(' ', '-')})")
        md_content.append("")
        
        # Sections
        for section_id, section in sorted(self.sections.items(), key=lambda x: x[1].order):
            md_content.append(f"## {section.title}")
            md_content.append("")
            md_content.append(section.content)
            md_content.append("")
        
        # API endpoints
        md_content.append("## API Endpoints")
        md_content.append("")
        
        # Group by tags
        tag_groups = {}
        for endpoint in self.endpoints.values():
            for tag in endpoint.tags:
                if tag not in tag_groups:
                    tag_groups[tag] = []
                tag_groups[tag].append(endpoint)
        
        for tag, endpoints in tag_groups.items():
            md_content.append(f"### {tag}")
            md_content.append("")
            
            for endpoint in endpoints:
                md_content.append(f"#### {endpoint.method} {endpoint.path}")
                md_content.append("")
                md_content.append(f"**{endpoint.summary}**")
                md_content.append("")
                md_content.append(endpoint.description)
                md_content.append("")
                
                # Parameters
                if endpoint.parameters:
                    md_content.append("**Parameters:**")
                    md_content.append("")
                    for param in endpoint.parameters:
                        param_desc = f"- `{param['name']}` ({param.get('type', 'string')})"
                        if param.get('required'):
                            param_desc += " - **Required**"
                        if param.get('description'):
                            param_desc += f": {param['description']}"
                        md_content.append(param_desc)
                    md_content.append("")
                
                # Request example
                request_example = self._get_example_content(endpoint.path, endpoint.method, ExampleType.REQUEST)
                if request_example:
                    md_content.append("**Request Example:**")
                    md_content.append("```json")
                    md_content.append(str(request_example))
                    md_content.append("```")
                    md_content.append("")
                
                # Response example
                response_example = self._get_example_content(endpoint.path, endpoint.method, ExampleType.RESPONSE)
                if response_example:
                    md_content.append("**Response Example:**")
                    md_content.append("```json")
                    md_content.append(str(response_example))
                    md_content.append("```")
                    md_content.append("")
        
        return "\n".join(md_content)
    
    def get_documentation_stats(self) -> Dict[str, Any]:
        """Get documentation statistics"""
        total_endpoints = len(self.endpoints)
        total_examples = len(self.examples)
        total_sections = len(self.sections)
        
        # Count by method
        method_counts = {}
        for endpoint in self.endpoints.values():
            method_counts[endpoint.method] = method_counts.get(endpoint.method, 0) + 1
        
        # Count by tags
        tag_counts = {}
        for endpoint in self.endpoints.values():
            for tag in endpoint.tags:
                tag_counts[tag] = tag_counts.get(tag, 0) + 1
        
        # Count by example type
        example_type_counts = {}
        for example in self.examples.values():
            example_type_counts[example.example_type.value] = example_type_counts.get(example.example_type.value, 0) + 1
        
        return {
            "total_endpoints": total_endpoints,
            "total_examples": total_examples,
            "total_sections": total_sections,
            "method_distribution": method_counts,
            "tag_distribution": tag_counts,
            "example_type_distribution": example_type_counts,
            "generated_documentations": len(self.documentations)
        }

# Initialize documentation generator
doc_generator = DocumentationGenerator()

# Register sample endpoints
doc_generator.register_endpoint(
    "/users",
    "GET",
    "List Users",
    "Retrieve a list of all users with optional filtering",
    parameters=[
        {"name": "limit", "in": "query", "required": False, "type": "integer", "description": "Number of users to return"},
        {"name": "offset", "in": "query", "required": False, "type": "integer", "description": "Number of users to skip"}
    ],
    responses={
        "200": {"description": "List of users", "content": {"application/json": {"schema": {"type": "array"}}}}
    },
    tags=["Users"]
)

doc_generator.register_endpoint(
    "/users",
    "POST",
    "Create User",
    "Create a new user account",
    request_body={
        "content": {
            "application/json": {
                "schema": {
                    "type": "object",
                    "properties": {
                        "username": {"type": "string"},
                        "email": {"type": "string"},
                        "password": {"type": "string"}
                    },
                    "required": ["username", "email", "password"]
                }
            }
        }
    },
    responses={
        "201": {"description": "User created successfully"},
        "400": {"description": "Invalid input"}
    },
    tags=["Users"]
)

doc_generator.register_endpoint(
    "/users/{user_id}",
    "GET",
    "Get User",
    "Retrieve user details by ID",
    parameters=[
        {"name": "user_id", "in": "path", "required": True, "type": "string", "description": "User ID"}
    ],
    responses={
        "200": {"description": "User details"},
        "404": {"description": "User not found"}
    },
    tags=["Users"]
)

# Add examples
doc_generator.add_example(
    "/users",
    "GET",
    ExampleType.RESPONSE,
    "Users List Response",
    "Example response for users list endpoint",
    {
        "users": [
            {"id": 1, "username": "john", "email": "john@example.com"},
            {"id": 2, "username": "jane", "email": "jane@example.com"}
        ],
        "total": 2,
        "limit": 10,
        "offset": 0
    }
)

doc_generator.add_example(
    "/users",
    "POST",
    ExampleType.REQUEST,
    "Create User Request",
    "Example request for creating a user",
    {
        "username": "newuser",
        "email": "newuser@example.com",
        "password": "securepassword123"
    }
)

# Add sections
doc_generator.add_section(
    "Introduction",
    "This API provides access to user management functionality. It allows you to create, read, update, and delete user accounts.",
    order=1
)

doc_generator.add_section(
    "Authentication",
    "All API requests require authentication using Bearer tokens. Include the token in the Authorization header:\n\n`Authorization: Bearer your-token-here`",
    order=2
)

doc_generator.add_section(
    "Error Handling",
    "The API uses standard HTTP status codes to indicate success or failure. Error responses include a detailed message and error code.",
    order=3
)

# API Endpoints
@app.get("/docs/openapi")
async def get_openapi_spec():
    """Get OpenAPI specification"""
    return doc_generator.generate_openapi_spec()

@app.get("/docs/swagger")
async def get_swagger_data():
    """Get Swagger UI data"""
    return doc_generator.generate_swagger_ui_data()

@app.get("/docs/postman")
async def get_postman_collection():
    """Get Postman collection"""
    return doc_generator.generate_postman_collection()

@app.get("/docs/markdown")
async def get_markdown_docs():
    """Get Markdown documentation"""
    markdown_content = doc_generator.generate_markdown_docs()
    return {"content": markdown_content, "format": "markdown"}

@app.post("/docs/endpoints")
async def register_endpoint(path: str, method: str, summary: str, description: str,
                           parameters: List[Dict[str, Any]] = None, request_body: Dict[str, Any] = None,
                           responses: Dict[str, Dict[str, Any]] = None, tags: List[str] = None):
    """Register API endpoint for documentation"""
    endpoint_key = doc_generator.register_endpoint(
        path, method, summary, description, parameters, request_body, responses, tags
    )
    return {"endpoint_key": endpoint_key, "message": "Endpoint registered successfully"}

@app.post("/docs/examples")
async def add_example(endpoint_path: str, method: str, example_type: ExampleType,
                    title: str, description: str, content: Dict[str, Any],
                    headers: Dict[str, str] = None):
    """Add documentation example"""
    example_id = doc_generator.add_example(
        endpoint_path, method, example_type, title, description, content, headers
    )
    return {"example_id": example_id, "message": "Example added successfully"}

@app.post("/docs/sections")
async def add_section(title: str, content: str, order: int = 0):
    """Add documentation section"""
    section_id = doc_generator.add_section(title, content, order)
    return {"section_id": section_id, "message": "Section added successfully"}

@app.get("/docs/stats")
async def get_documentation_stats():
    """Get documentation statistics"""
    return doc_generator.get_documentation_stats()

# Demo endpoints
@app.post("/demo/generate-complete-docs")
async def generate_complete_documentation():
    """Generate complete documentation in all formats"""
    
    # Generate all documentation formats
    openapi_spec = doc_generator.generate_openapi_spec()
    swagger_data = doc_generator.generate_swagger_ui_data()
    postman_collection = doc_generator.generate_postman_collection()
    markdown_docs = doc_generator.generate_markdown_docs()
    
    stats = doc_generator.get_documentation_stats()
    
    return {
        "message": "Complete documentation generated",
        "formats": {
            "openapi": {"spec": openapi_spec, "format": "json"},
            "swagger": {"data": swagger_data, "format": "json"},
            "postman": {"collection": postman_collection, "format": "json"},
            "markdown": {"content": markdown_docs, "format": "markdown"}
        },
        "statistics": stats
    }

@app.post("/demo/setup-comprehensive-examples")
async def setup_comprehensive_examples():
    """Setup comprehensive examples for all endpoints"""
    
    examples_added = []
    
    # Add more examples for existing endpoints
    examples_data = [
        {
            "endpoint": "/users",
            "method": "GET",
            "type": ExampleType.REQUEST,
            "title": "Users List with Filters",
            "description": "Example request with query parameters",
            "content": {"limit": 5, "offset": 0, "status": "active"}
        },
        {
            "endpoint": "/users/{user_id}",
            "method": "GET",
            "type": ExampleType.RESPONSE,
            "title": "User Details Response",
            "description": "Example response for user details",
            "content": {
                "id": 1,
                "username": "john",
                "email": "john@example.com",
                "created_at": "2023-01-01T00:00:00Z",
                "status": "active"
            }
        },
        {
            "endpoint": "/users",
            "method": "POST",
            "type": ExampleType.RESPONSE,
            "title": "Create User Success Response",
            "description": "Example response after successful user creation",
            "content": {
                "id": 123,
                "username": "newuser",
                "email": "newuser@example.com",
                "created_at": "2023-01-01T00:00:00Z",
                "status": "active"
            }
        },
        {
            "endpoint": "/users",
            "method": "POST",
            "type": ExampleType.ERROR,
            "title": "Validation Error Response",
            "description": "Example response for validation errors",
            "content": {
                "error": "Validation Error",
                "message": "Invalid input data",
                "details": {
                    "username": ["Username is required"],
                    "email": ["Invalid email format"]
                }
            }
        }
    ]
    
    for example_data in examples_data:
        example_id = doc_generator.add_example(
            example_data["endpoint"],
            example_data["method"],
            example_data["type"],
            example_data["title"],
            example_data["description"],
            example_data["content"]
        )
        examples_added.append(example_id)
    
    return {
        "message": f"Added {len(examples_added)} comprehensive examples",
        "example_ids": examples_added,
        "total_examples": len(doc_generator.examples)
    }

@app.post("/demo/test-documentation-generation")
async def test_documentation_generation():
    """Test documentation generation capabilities"""
    
    # Test each format
    test_results = {}
    
    # Test OpenAPI generation
    try:
        openapi_spec = doc_generator.generate_openapi_spec()
        test_results["openapi"] = {
            "success": True,
            "endpoints_count": len(openapi_spec.get("paths", {})),
            "components_count": len(openapi_spec.get("components", {}))
        }
    except Exception as e:
        test_results["openapi"] = {"success": False, "error": str(e)}
    
    # Test Swagger generation
    try:
        swagger_data = doc_generator.generate_swagger_ui_data()
        test_results["swagger"] = {
            "success": True,
            "has_config": "config" in swagger_data,
            "has_spec": "spec" in swagger_data
        }
    except Exception as e:
        test_results["swagger"] = {"success": False, "error": str(e)}
    
    # Test Postman generation
    try:
        postman_collection = doc_generator.generate_postman_collection()
        test_results["postman"] = {
            "success": True,
            "items_count": len(postman_collection.get("item", [])),
            "has_info": "info" in postman_collection
        }
    except Exception as e:
        test_results["postman"] = {"success": False, "error": str(e)}
    
    # Test Markdown generation
    try:
        markdown_content = doc_generator.generate_markdown_docs()
        test_results["markdown"] = {
            "success": True,
            "content_length": len(markdown_content),
            "has_headers": "##" in markdown_content
        }
    except Exception as e:
        test_results["markdown"] = {"success": False, "error": str(e)}
    
    stats = doc_generator.get_documentation_stats()
    
    return {
        "message": "Documentation generation test completed",
        "test_results": test_results,
        "statistics": stats,
        "summary": {
            "successful_formats": len([r for r in test_results.values() if r["success"]]),
            "failed_formats": len([r for r in test_results.values() if not r["success"]])
        }
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API Documentation",
        "documentation_types": [t.value for t in DocumentationType],
        "formats": [f.value for f in DocumentationFormat],
        "example_types": [t.value for t in ExampleType],
        "endpoints": {
            "specs": {
                "openapi": "GET /docs/openapi",
                "swagger": "GET /docs/swagger",
                "postman": "GET /docs/postman",
                "markdown": "GET /docs/markdown"
            },
            "management": {
                "register_endpoint": "POST /docs/endpoints",
                "add_example": "POST /docs/examples",
                "add_section": "POST /docs/sections",
                "stats": "GET /docs/stats"
            }
        },
        "demo": {
            "generate_docs": "/demo/generate-complete-docs",
            "setup_examples": "/demo/setup-comprehensive-examples",
            "test_generation": "/demo/test-documentation-generation"
        },
        "features": [
            "OpenAPI 3.0 specification generation",
            "Swagger UI integration",
            "Postman collection export",
            "Markdown documentation",
            "Interactive examples",
            "Parameter documentation",
            "Response examples",
            "Error documentation"
        ],
        "documentation_concepts": {
            "openapi_spec": "Standard API specification format",
            "swagger_ui": "Interactive API documentation",
            "postman_collection": "API testing and development tool",
            "markdown_docs": "Human-readable documentation"
        },
        "best_practices": {
            "comprehensive_examples": "Include request/response examples",
            "clear_descriptions": "Provide clear and concise descriptions",
            "error_documentation": "Document all possible error responses",
            "versioning": "Include API versioning information"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
