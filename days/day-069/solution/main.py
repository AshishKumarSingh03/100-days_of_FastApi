"""
Day 069 Solution: Advanced API Documentation
Demonstrates sophisticated documentation generation and management.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

app = FastAPI(
    title="Advanced API Documentation",
    description="Sophisticated documentation generation and management demonstration",
    version="1.0.0"
)

# Enums
class DocumentationType(str, Enum):
    OPENAPI = "openapi"
    SWAGGER = "swagger"
    REDOC = "redoc"
    POSTMAN = "postman"
    MARKDOWN = "markdown"
    RAML = "raml"

class DocumentationFormat(str, Enum):
    JSON = "json"
    YAML = "yaml"
    HTML = "html"
    PDF = "pdf"

class DocumentationStatus(str, Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    DEPRECATED = "deprecated"
    ARCHIVED = "archived"

# Models
class DocumentationSection(BaseModel):
    id: str
    title: str
    content: str
    order: int
    parent_id: Optional[str] = None
    tags: List[str] = []
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

class DocumentationExample(BaseModel):
    id: str
    title: str
    description: str
    endpoint: str
    method: str
    request_example: Dict[str, Any]
    response_example: Dict[str, Any]
    tags: List[str] = []
    created_at: datetime = Field(default_factory=datetime.now)

class DocumentationVersion(BaseModel):
    id: str
    version: str
    title: str
    description: str
    status: DocumentationStatus
    sections: List[str]  # Section IDs
    examples: List[str]  # Example IDs
    created_at: datetime = Field(default_factory=datetime.now)
    published_at: Optional[datetime] = None

class DocumentationExport(BaseModel):
    id: str
    version_id: str
    doc_type: DocumentationType
    format: DocumentationFormat
    file_path: str
    file_size: int
    created_at: datetime = Field(default_factory=datetime.now)

# Advanced Documentation Manager
class AdvancedDocumentationManager:
    def __init__(self):
        self.sections = {}
        self.examples = {}
        self.versions = {}
        self.exports = {}
        self.next_section_id = 1
        self.next_example_id = 1
        self.next_version_id = 1
        self.next_export_id = 1
    
    def create_section(self, title: str, content: str, order: int = 0,
                     parent_id: str = None, tags: List[str] = None) -> str:
        """Create documentation section"""
        section_id = f"section_{self.next_section_id:06d}"
        self.next_section_id += 1
        
        section = DocumentationSection(
            id=section_id,
            title=title,
            content=content,
            order=order,
            parent_id=parent_id,
            tags=tags or []
        )
        
        self.sections[section_id] = section
        return section_id
    
    def create_example(self, title: str, description: str, endpoint: str,
                    method: str, request_example: Dict[str, Any],
                    response_example: Dict[str, Any], tags: List[str] = None) -> str:
        """Create documentation example"""
        example_id = f"example_{self.next_example_id:06d}"
        self.next_example_id += 1
        
        example = DocumentationExample(
            id=example_id,
            title=title,
            description=description,
            endpoint=endpoint,
            method=method,
            request_example=request_example,
            response_example=response_example,
            tags=tags or []
        )
        
        self.examples[example_id] = example
        return example_id
    
    def create_version(self, version: str, title: str, description: str,
                     status: DocumentationStatus = DocumentationStatus.DRAFT,
                     section_ids: List[str] = None, example_ids: List[str] = None) -> str:
        """Create documentation version"""
        version_id = f"version_{self.next_version_id:06d}"
        self.next_version_id += 1
        
        doc_version = DocumentationVersion(
            id=version_id,
            version=version,
            title=title,
            description=description,
            status=status,
            sections=section_ids or [],
            examples=example_ids or []
        )
        
        if status == DocumentationStatus.PUBLISHED:
            doc_version.published_at = datetime.now()
        
        self.versions[version_id] = doc_version
        return version_id
    
    def generate_openapi_spec(self, version_id: str) -> Dict[str, Any]:
        """Generate OpenAPI specification"""
        version = self.versions.get(version_id)
        if not version:
            return {}
        
        # Get sections and examples for this version
        sections = [self.sections.get(sid) for sid in version.sections if sid in self.sections]
        examples = [self.examples.get(eid) for eid in version.examples if eid in self.examples]
        
        # Generate OpenAPI spec
        openapi_spec = {
            "openapi": "3.0.0",
            "info": {
                "title": version.title,
                "description": version.description,
                "version": version.version,
                "contact": {
                    "name": "API Team",
                    "email": "api@example.com"
                },
                "license": {
                    "name": "MIT"
                }
            },
            "servers": [
                {
                    "url": "https://api.example.com/v1",
                    "description": "Production server"
                },
                {
                    "url": "https://staging-api.example.com/v1",
                    "description": "Staging server"
                }
            ],
            "paths": {},
            "components": {
                "schemas": {},
                "responses": {},
                "examples": {}
            },
            "tags": []
        }
        
        # Process examples to generate paths
        for example in examples:
            if example.endpoint not in openapi_spec["paths"]:
                openapi_spec["paths"][example.endpoint] = {}
            
            method = example.method.lower()
            openapi_spec["paths"][example.endpoint][method] = {
                "summary": example.title,
                "description": example.description,
                "tags": example.tags,
                "requestBody": {
                    "content": {
                        "application/json": {
                            "example": example.request_example
                        }
                    }
                },
                "responses": {
                    "200": {
                        "description": "Successful response",
                        "content": {
                            "application/json": {
                                "example": example.response_example
                            }
                        }
                    }
                }
            }
        
        # Add tags from examples
        all_tags = set()
        for example in examples:
            all_tags.update(example.tags)
        
        for tag in all_tags:
            openapi_spec["tags"].append({
                "name": tag,
                "description": f"{tag} related operations"
            })
        
        return openapi_spec
    
    def generate_postman_collection(self, version_id: str) -> Dict[str, Any]:
        """Generate Postman collection"""
        version = self.versions.get(version_id)
        if not version:
            return {}
        
        examples = [self.examples.get(eid) for eid in version.examples if eid in self.examples]
        
        postman_collection = {
            "info": {
                "name": f"{version.title} - {version.version}",
                "description": version.description,
                "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
            },
            "item": [],
            "variable": [
                {
                    "key": "baseUrl",
                    "value": "https://api.example.com/v1"
                }
            ]
        }
        
        for example in examples:
            postman_item = {
                "name": example.title,
                "request": {
                    "method": example.method,
                    "header": [
                        {
                            "key": "Content-Type",
                            "value": "application/json"
                        }
                    ],
                    "body": {
                        "mode": "raw",
                        "raw": str(example.request_example),
                        "options": {
                            "raw": {
                                "language": "json"
                            }
                        }
                    },
                    "url": {
                        "raw": "{{baseUrl}}" + example.endpoint,
                        "host": ["{{baseUrl}}"],
                        "path": example.endpoint.lstrip("/").split("/")
                    }
                },
                "response": []
            }
            
            postman_collection["item"].append(postman_item)
        
        return postman_collection
    
    def generate_markdown_docs(self, version_id: str) -> str:
        """Generate Markdown documentation"""
        version = self.versions.get(version_id)
        if not version:
            return ""
        
        sections = [self.sections.get(sid) for sid in version.sections if sid in self.sections]
        examples = [self.examples.get(eid) for eid in version.examples if eid in self.examples]
        
        # Sort sections by order
        sections.sort(key=lambda x: x.order if x else 999)
        
        markdown = f"# {version.title}\n\n"
        markdown += f"**Version:** {version.version}\n\n"
        markdown += f"**Status:** {version.status.value}\n\n"
        markdown += f"**Description:** {version.description}\n\n"
        
        # Add sections
        markdown += "## Documentation Sections\n\n"
        for section in sections:
            if section:
                markdown += f"### {section.title}\n\n"
                markdown += f"{section.content}\n\n"
        
        # Add examples
        markdown += "## API Examples\n\n"
        for example in examples:
            if example:
                markdown += f"### {example.title}\n\n"
                markdown += f"**Description:** {example.description}\n\n"
                markdown += f"**Endpoint:** `{example.method} {example.endpoint}`\n\n"
                
                if example.request_example:
                    markdown += "**Request Example:**\n"
                    markdown += "```json\n"
                    markdown += str(example.request_example)
                    markdown += "\n```\n\n"
                
                if example.response_example:
                    markdown += "**Response Example:**\n"
                    markdown += "```json\n"
                    markdown += str(example.response_example)
                    markdown += "\n```\n\n"
        
        return markdown
    
    def export_documentation(self, version_id: str, doc_type: DocumentationType,
                           format: DocumentationFormat) -> str:
        """Export documentation in specified format"""
        export_id = f"export_{self.next_export_id:06d}"
        self.next_export_id += 1
        
        # Generate content based on type
        if doc_type == DocumentationType.OPENAPI:
            content = self.generate_openapi_spec(version_id)
            file_extension = "json"
        elif doc_type == DocumentationType.POSTMAN:
            content = self.generate_postman_collection(version_id)
            file_extension = "json"
        elif doc_type == DocumentationType.MARKDOWN:
            content = self.generate_markdown_docs(version_id)
            file_extension = "md"
        else:
            content = {"error": "Unsupported documentation type"}
            file_extension = "txt"
        
        # Convert to specified format
        if format == DocumentationFormat.JSON:
            if isinstance(content, dict):
                import json
                file_content = json.dumps(content, indent=2)
            else:
                file_content = str(content)
        elif format == DocumentationFormat.YAML:
            if isinstance(content, dict):
                import yaml
                file_content = yaml.dump(content, default_flow_style=False)
            else:
                file_content = str(content)
        else:
            file_content = str(content)
        
        # Simulate file creation
        file_path = f"/docs/{doc_type.value}_{version_id}.{file_extension}"
        file_size = len(file_content.encode('utf-8'))
        
        export = DocumentationExport(
            id=export_id,
            version_id=version_id,
            doc_type=doc_type,
            format=format,
            file_path=file_path,
            file_size=file_size
        )
        
        self.exports[export_id] = export
        return export_id
    
    def get_version_tree(self, version_id: str) -> Dict[str, Any]:
        """Get hierarchical tree of documentation"""
        version = self.versions.get(version_id)
        if not version:
            return {}
        
        sections = [self.sections.get(sid) for sid in version.sections if sid in self.sections]
        examples = [self.examples.get(eid) for eid in version.examples if eid in self.examples]
        
        # Build section tree
        section_tree = {}
        root_sections = []
        
        # First pass: collect all sections
        for section in sections:
            if section:
                section_tree[section.id] = {
                    "section": section.dict(),
                    "children": []
                }
                
                if not section.parent_id:
                    root_sections.append(section.id)
        
        # Second pass: build hierarchy
        for section in sections:
            if section and section.parent_id:
                if section.parent_id in section_tree:
                    section_tree[section.parent_id]["children"].append(section.id)
        
        # Build tree structure
        def build_tree(section_ids):
            tree = []
            for sid in section_ids:
                if sid in section_tree:
                    node = section_tree[sid]
                    node["children"] = build_tree(node["children"])
                    tree.append(node)
            return tree
        
        tree_structure = build_tree(root_sections)
        
        return {
            "version": version.dict(),
            "tree": tree_structure,
            "examples": [ex.dict() for ex in examples if ex]
        }
    
    def get_documentation_stats(self) -> Dict[str, Any]:
        """Get documentation statistics"""
        total_sections = len(self.sections)
        total_examples = len(self.examples)
        total_versions = len(self.versions)
        total_exports = len(self.exports)
        
        # Count by status
        status_counts = {}
        for version in self.versions.values():
            status = version.status.value
            status_counts[status] = status_counts.get(status, 0) + 1
        
        # Count by type
        type_counts = {}
        for export in self.exports.values():
            doc_type = export.doc_type.value
            type_counts[doc_type] = type_counts.get(doc_type, 0) + 1
        
        return {
            "total_sections": total_sections,
            "total_examples": total_examples,
            "total_versions": total_versions,
            "total_exports": total_exports,
            "version_status_distribution": status_counts,
            "export_type_distribution": type_counts,
            "latest_version": max(self.versions.values(), key=lambda x: x.created_at).version if self.versions else None
        }

# Initialize documentation manager
doc_manager = AdvancedDocumentationManager()

# Create sample documentation sections
doc_manager.create_section("Introduction", "Welcome to our API documentation. This guide will help you get started with our API.", 0)
doc_manager.create_section("Authentication", "Learn how to authenticate with our API using various methods.", 1)
doc_manager.create_section("Endpoints", "Complete reference for all available API endpoints.", 2)
doc_manager.create_section("Error Handling", "Understand error codes and how to handle them.", 3)
doc_manager.create_section("Rate Limiting", "Learn about rate limiting policies and best practices.", 4)

# Create sample examples
doc_manager.create_example(
    "Get User Profile",
    "Retrieve user profile information",
    "/api/users/{id}",
    "GET",
    {"headers": {"Authorization": "Bearer token"}},
    {"id": 1, "name": "John Doe", "email": "john@example.com"},
    ["users", "profile"]
)

doc_manager.create_example(
    "Create User",
    "Create a new user account",
    "/api/users",
    "POST",
    {"name": "Jane Doe", "email": "jane@example.com", "password": "secure123"},
    {"id": 2, "name": "Jane Doe", "email": "jane@example.com"},
    ["users", "create"]
)

# Create sample version
version_id = doc_manager.create_version(
    "1.0.0",
    "API Documentation v1.0.0",
    "Complete API documentation for version 1.0.0",
    DocumentationStatus.PUBLISHED,
    list(doc_manager.sections.keys()),
    list(doc_manager.examples.keys())
)

# API Endpoints
@app.post("/documentation/sections")
async def create_section(title: str, content: str, order: int = 0,
                     parent_id: str = None, tags: List[str] = None):
    """Create documentation section"""
    section_id = doc_manager.create_section(title, content, order, parent_id, tags)
    return {"section_id": section_id, "message": "Section created successfully"}

@app.get("/documentation/sections")
async def list_sections():
    """List all documentation sections"""
    return {"sections": [section.dict() for section in doc_manager.sections.values()]}

@app.post("/documentation/examples")
async def create_example(title: str, description: str, endpoint: str,
                    method: str, request_example: Dict[str, Any],
                    response_example: Dict[str, Any], tags: List[str] = None):
    """Create documentation example"""
    example_id = doc_manager.create_example(
        title, description, endpoint, method, request_example, response_example, tags
    )
    return {"example_id": example_id, "message": "Example created successfully"}

@app.get("/documentation/examples")
async def list_examples():
    """List all documentation examples"""
    return {"examples": [example.dict() for example in doc_manager.examples.values()]}

@app.post("/documentation/versions")
async def create_version(version: str, title: str, description: str,
                     status: DocumentationStatus = DocumentationStatus.DRAFT,
                     section_ids: List[str] = None, example_ids: List[str] = None):
    """Create documentation version"""
    version_id = doc_manager.create_version(
        version, title, description, status, section_ids, example_ids
    )
    return {"version_id": version_id, "message": "Version created successfully"}

@app.get("/documentation/versions")
async def list_versions():
    """List all documentation versions"""
    return {"versions": [version.dict() for version in doc_manager.versions.values()]}

@app.get("/documentation/versions/{version_id}/openapi")
async def get_openapi_spec(version_id: str):
    """Get OpenAPI specification for version"""
    spec = doc_manager.generate_openapi_spec(version_id)
    return spec

@app.get("/documentation/versions/{version_id}/postman")
async def get_postman_collection(version_id: str):
    """Get Postman collection for version"""
    collection = doc_manager.generate_postman_collection(version_id)
    return collection

@app.get("/documentation/versions/{version_id}/markdown")
async def get_markdown_docs(version_id: str):
    """Get Markdown documentation for version"""
    markdown = doc_manager.generate_markdown_docs(version_id)
    return {"markdown": markdown}

@app.get("/documentation/versions/{version_id}/tree")
async def get_version_tree(version_id: str):
    """Get hierarchical documentation tree"""
    tree = doc_manager.get_version_tree(version_id)
    return tree

@app.post("/documentation/versions/{version_id}/export")
async def export_documentation(version_id: str, doc_type: DocumentationType,
                           format: DocumentationFormat):
    """Export documentation"""
    export_id = doc_manager.export_documentation(version_id, doc_type, format)
    return {"export_id": export_id, "message": "Documentation exported successfully"}

@app.get("/documentation/exports")
async def list_exports():
    """List all documentation exports"""
    return {"exports": [export.dict() for export in doc_manager.exports.values()]}

@app.get("/documentation/statistics")
async def get_documentation_stats():
    """Get documentation statistics"""
    return doc_manager.get_documentation_stats()

# Demo endpoints
@app.post("/demo/generate-all-formats")
async def generate_all_formats():
    """Generate documentation in all formats"""
    
    formats = [
        (DocumentationType.OPENAPI, DocumentationFormat.JSON),
        (DocumentationType.POSTMAN, DocumentationFormat.JSON),
        (DocumentationType.MARKDOWN, DocumentationFormat.HTML)
    ]
    
    generated_exports = []
    
    for doc_type, format_type in formats:
        export_id = doc_manager.export_documentation(version_id, doc_type, format_type)
        export = doc_manager.exports.get(export_id)
        
        generated_exports.append({
            "doc_type": doc_type.value,
            "format": format_type.value,
            "export_id": export_id,
            "file_path": export.file_path,
            "file_size": export.file_size
        })
    
    return {
        "message": "All documentation formats generated",
        "exports": generated_exports,
        "version_id": version_id
    }

@app.post("/demo/documentation-workflow")
async def documentation_workflow_demo():
    """Demonstrate complete documentation workflow"""
    
    # Step 1: Create new sections
    new_sections = [
        ("Getting Started", "Quick start guide for new users", 5),
        ("Advanced Features", "Advanced API features and usage", 6),
        ("Troubleshooting", "Common issues and solutions", 7)
    ]
    
    created_sections = []
    for title, content, order in new_sections:
        section_id = doc_manager.create_section(title, content, order)
        created_sections.append(section_id)
    
    # Step 2: Create new examples
    new_examples = [
        ("Update User", "Update existing user information", "PUT", "/api/users/{id}"),
        ("Delete User", "Delete user account", "DELETE", "/api/users/{id}"),
        ("List Users", "Get list of all users", "GET", "/api/users")
    ]
    
    created_examples = []
    for title, method, endpoint in new_examples:
        example_id = doc_manager.create_example(
            title, f"Example for {title}", endpoint, method,
            {"updated_data": "example"}, {"success": True}
        )
        created_examples.append(example_id)
    
    # Step 3: Create new version
    new_version_id = doc_manager.create_version(
        "1.1.0",
        "API Documentation v1.1.0",
        "Updated documentation with new features",
        DocumentationStatus.DRAFT,
        created_sections,
        created_examples
    )
    
    # Step 4: Generate documentation
    openapi_spec = doc_manager.generate_openapi_spec(new_version_id)
    markdown_docs = doc_manager.generate_markdown_docs(new_version_id)
    version_tree = doc_manager.get_version_tree(new_version_id)
    
    return {
        "message": "Documentation workflow completed",
        "steps": {
            "1_sections_created": len(created_sections),
            "2_examples_created": len(created_examples),
            "3_version_created": new_version_id,
            "4_documentation_generated": {
                "openapi_spec_size": len(str(openapi_spec)),
                "markdown_docs_size": len(markdown_docs),
                "tree_sections": len(version_tree["tree"])
            }
        },
        "version_tree": version_tree
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API Documentation",
        "documentation_types": [t.value for t in DocumentationType],
        "formats": [f.value for f in DocumentationFormat],
        "statuses": [s.value for s in DocumentationStatus],
        "endpoints": {
            "sections": {
                "create": "POST /documentation/sections",
                "list": "GET /documentation/sections"
            },
            "examples": {
                "create": "POST /documentation/examples",
                "list": "GET /documentation/examples"
            },
            "versions": {
                "create": "POST /documentation/versions",
                "list": "GET /documentation/versions",
                "openapi": "GET /documentation/versions/{version_id}/openapi",
                "postman": "GET /documentation/versions/{version_id}/postman",
                "markdown": "GET /documentation/versions/{version_id}/markdown",
                "tree": "GET /documentation/versions/{version_id}/tree",
                "export": "POST /documentation/versions/{version_id}/export"
            },
            "exports": {
                "list": "GET /documentation/exports"
            },
            "statistics": "GET /documentation/statistics"
        },
        "demo": {
            "generate_formats": "/demo/generate-all-formats",
            "documentation_workflow": "/demo/documentation-workflow"
        },
        "features": [
            "Multiple documentation formats",
            "Version management",
            "Hierarchical sections",
            "Interactive examples",
            "Export capabilities",
            "OpenAPI specification generation",
            "Postman collection generation",
            "Markdown documentation"
        ],
        "documentation_concepts": {
            "openapi": "Standard API specification format",
            "swagger": "Interactive API documentation",
            "postman": "API testing collection format",
            "markdown": "Human-readable documentation format",
            "versioning": "Managing multiple API versions"
        },
        "export_formats": {
            "openapi_json": "OpenAPI specification in JSON format",
            "postman_collection": "Postman testing collection",
            "markdown_docs": "Markdown documentation",
            "html_docs": "HTML documentation",
            "pdf_docs": "PDF documentation"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
