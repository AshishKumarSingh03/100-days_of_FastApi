"""
Day 034 Solution: API Documentation & OpenAPI Specification
Demonstrates comprehensive API documentation and OpenAPI customization.
"""

from fastapi import FastAPI, HTTPException
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.openapi.utils import get_openapi
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

app = FastAPI(
    title="API Documentation & OpenAPI Specification",
    description="Comprehensive API documentation demonstration",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Enums
class DocumentType(str, Enum):
    SWAGGER = "swagger"
    REDOC = "redoc"
    OPENAPI = "openapi"

class ApiCategory(str, Enum):
    USERS = "users"
    PRODUCTS = "products"
    ORDERS = "orders"
    AUTHENTICATION = "authentication"

# Models
class User(BaseModel):
    id: int
    username: str = Field(..., min_length=3, max_length=50, description="Unique username")
    email: str = Field(..., description="User email address")
    full_name: Optional[str] = Field(None, max_length=100, description="User full name")
    is_active: bool = Field(True, description="Whether the user is active")
    created_at: datetime = Field(default_factory=datetime.now, description="Account creation timestamp")
    
    class Config:
        schema_extra = {
            "example": {
                "id": 1,
                "username": "johndoe",
                "email": "john@example.com",
                "full_name": "John Doe",
                "is_active": True
            }
        }

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str
    full_name: Optional[str] = None
    password: str = Field(..., min_length=8, description="User password")
    
    class Config:
        schema_extra = {
            "example": {
                "username": "johndoe",
                "email": "john@example.com",
                "full_name": "John Doe",
                "password": "secretpassword"
            }
        }

class Product(BaseModel):
    id: int
    name: str = Field(..., description="Product name")
    description: Optional[str] = Field(None, description="Product description")
    price: float = Field(..., gt=0, description="Product price")
    in_stock: bool = Field(True, description="Whether product is in stock")
    category: str = Field(..., description="Product category")
    tags: List[str] = Field(default_factory=list, description="Product tags")
    created_at: datetime = Field(default_factory=datetime.now)
    
    class Config:
        schema_extra = {
            "example": {
                "id": 1,
                "name": "Laptop",
                "description": "High-performance laptop",
                "price": 999.99,
                "in_stock": True,
                "category": "Electronics",
                "tags": ["computer", "portable"]
            }
        }

class ProductCreate(BaseModel):
    name: str
    description: Optional[str] = None
    price: float = Field(..., gt=0)
    category: str
    tags: List[str] = []
    
    class Config:
        schema_extra = {
            "example": {
                "name": "Laptop",
                "description": "High-performance laptop",
                "price": 999.99,
                "category": "Electronics",
                "tags": ["computer", "portable"]
            }
        }

class Order(BaseModel):
    id: int
    user_id: int
    items: List[Dict[str, Any]]
    total_amount: float
    status: str
    created_at: datetime = Field(default_factory=datetime.now)
    
    class Config:
        schema_extra = {
            "example": {
                "id": 1,
                "user_id": 1,
                "items": [{"product_id": 1, "quantity": 2, "price": 999.99}],
                "total_amount": 1999.98,
                "status": "pending"
            }
        }

# Documentation Manager
class DocumentationManager:
    def __init__(self):
        self.custom_docs = {}
        self.api_examples = {}
        self.endpoint_metadata = {}
    
    def add_endpoint_metadata(self, path: str, method: str, metadata: Dict[str, Any]):
        """Add metadata for an endpoint"""
        key = f"{method.upper()}:{path}"
        self.endpoint_metadata[key] = metadata
    
    def get_endpoint_metadata(self, path: str, method: str) -> Optional[Dict[str, Any]]:
        """Get metadata for an endpoint"""
        key = f"{method.upper()}:{path}"
        return self.endpoint_metadata.get(key)
    
    def add_api_example(self, category: str, example: Dict[str, Any]):
        """Add API example"""
        if category not in self.api_examples:
            self.api_examples[category] = []
        self.api_examples[category].append(example)
    
    def get_api_examples(self, category: str = None) -> Dict[str, List[Dict[str, Any]]]:
        """Get API examples by category"""
        if category:
            return {category: self.api_examples.get(category, [])}
        return self.api_examples

# Mock Data Store
class MockDataStore:
    def __init__(self):
        self.users = {}
        self.products = {}
        self.orders = {}
        self.next_user_id = 1
        self.next_product_id = 1
        self.next_order_id = 1
    
    def create_user(self, user_data: UserCreate) -> User:
        user_id = self.next_user_id
        self.next_user_id += 1
        
        user = User(
            id=user_id,
            username=user_data.username,
            email=user_data.email,
            full_name=user_data.full_name,
            is_active=True
        )
        
        self.users[user_id] = user
        return user
    
    def get_user(self, user_id: int) -> Optional[User]:
        return self.users.get(user_id)
    
    def list_users(self) -> List[User]:
        return list(self.users.values())
    
    def create_product(self, product_data: ProductCreate) -> Product:
        product_id = self.next_product_id
        self.next_product_id += 1
        
        product = Product(
            id=product_id,
            name=product_data.name,
            description=product_data.description,
            price=product_data.price,
            category=product_data.category,
            tags=product_data.tags
        )
        
        self.products[product_id] = product
        return product
    
    def get_product(self, product_id: int) -> Optional[Product]:
        return self.products.get(product_id)
    
    def list_products(self) -> List[Product]:
        return list(self.products.values())

# Initialize components
data_store = MockDataStore()
doc_manager = DocumentationManager()

# Custom OpenAPI schema
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title="FastAPI Documentation Demo",
        version="1.0.0",
        description="""
        ## Comprehensive API Documentation
        
        This API demonstrates various documentation features including:
        
        * **Detailed Schemas**: Rich Pydantic models with examples
        * **Custom Metadata**: Endpoint descriptions and tags
        * **API Examples**: Usage examples for different categories
        * **Error Handling**: Proper error responses
        * **Authentication**: Security schemes (if implemented)
        
        ### Categories
        
        - **Users**: User management operations
        - **Products**: Product catalog management
        - **Orders**: Order processing and management
        - **Authentication**: User authentication (if implemented)
        
        ### Usage Examples
        
        Check the `/docs/documentation-examples` endpoint for detailed usage examples.
        """,
        routes=app.routes,
    )
    
    # Add custom information
    openapi_schema["info"]["contact"] = {
        "name": "API Support",
        "email": "support@example.com",
        "url": "https://example.com/support"
    }
    
    openapi_schema["info"]["license"] = {
        "name": "MIT",
        "url": "https://opensource.org/licenses/MIT"
    }
    
    # Add servers
    openapi_schema["servers"] = [
        {"url": "http://localhost:8000", "description": "Development server"},
        {"url": "https://api.example.com", "description": "Production server"},
        {"url": "https://staging-api.example.com", "description": "Staging server"}
    ]
    
    # Add tags
    openapi_schema["tags"] = [
        {
            "name": "users",
            "description": "User management operations",
            "externalDocs": {
                "description": "User management guide",
                "url": "https://example.com/docs/users"
            }
        },
        {
            "name": "products",
            "description": "Product catalog management",
            "externalDocs": {
                "description": "Product guide",
                "url": "https://example.com/docs/products"
            }
        },
        {
            "name": "orders",
            "description": "Order processing and management",
            "externalDocs": {
                "description": "Order guide",
                "url": "https://example.com/docs/orders"
            }
        },
        {
            "name": "documentation",
            "description": "API documentation and examples"
        }
    ]
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema

# Set custom OpenAPI schema
app.openapi = custom_openapi

# API Endpoints with comprehensive documentation

@app.post(
    "/users",
    response_model=User,
    tags=["users"],
    summary="Create a new user",
    description="""
    Create a new user account with the provided information.
    
    **Requirements:**
    - Username must be 3-50 characters long
    - Email must be a valid email address
    - Password must be at least 8 characters long
    
    **Response:**
    Returns the created user object with generated ID and timestamps.
    
    **Errors:**
    - 400: Invalid input data
    - 409: Username or email already exists
    """,
    responses={
        201: {"description": "User created successfully", "model": User},
        400: {"description": "Invalid input data"},
        409: {"description": "Username or email already exists"}
    }
)
async def create_user(user_data: UserCreate):
    """Create a new user account"""
    user = data_store.create_user(user_data)
    return user

@app.get(
    "/users",
    response_model=List[User],
    tags=["users"],
    summary="List all users",
    description="Retrieve a list of all registered users in the system.",
    responses={
        200: {"description": "List of users retrieved successfully"}
    }
)
async def list_users():
    """Get all users"""
    return data_store.list_users()

@app.get(
    "/users/{user_id}",
    response_model=User,
    tags=["users"],
    summary="Get user by ID",
    description="Retrieve detailed information about a specific user.",
    responses={
        200: {"description": "User retrieved successfully", "model": User},
        404: {"description": "User not found"}
    }
)
async def get_user(user_id: int):
    """Get user by ID"""
    user = data_store.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.post(
    "/products",
    response_model=Product,
    tags=["products"],
    summary="Create a new product",
    description="""
    Add a new product to the catalog.
    
    **Fields:**
    - `name`: Product name (required)
    - `description`: Detailed product description (optional)
    - `price`: Product price (must be greater than 0)
    - `category`: Product category (required)
    - `tags`: List of product tags (optional)
    
    **Validation:**
    - Price must be a positive number
    - Name and category are required fields
    """,
    responses={
        201: {"description": "Product created successfully", "model": Product},
        400: {"description": "Invalid input data"}
    }
)
async def create_product(product_data: ProductCreate):
    """Create a new product"""
    product = data_store.create_product(product_data)
    return product

@app.get(
    "/products",
    response_model=List[Product],
    tags=["products"],
    summary="List all products",
    description="Retrieve a list of all available products in the catalog.",
    responses={
        200: {"description": "Products retrieved successfully"}
    }
)
async def list_products():
    """Get all products"""
    return data_store.list_products()

@app.get(
    "/products/{product_id}",
    response_model=Product,
    tags=["products"],
    summary="Get product by ID",
    description="Retrieve detailed information about a specific product.",
    responses={
        200: {"description": "Product retrieved successfully", "model": Product},
        404: {"description": "Product not found"}
    }
)
async def get_product(product_id: int):
    """Get product by ID"""
    product = data_store.get_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

# Documentation endpoints
@app.get(
    "/docs/documentation-examples",
    tags=["documentation"],
    summary="Get API usage examples",
    description="Retrieve comprehensive usage examples for different API categories."
)
async def get_documentation_examples():
    """Get API usage examples"""
    
    examples = {
        "users": {
            "create_user": {
                "method": "POST",
                "url": "/users",
                "body": {
                    "username": "johndoe",
                    "email": "john@example.com",
                    "full_name": "John Doe",
                    "password": "secretpassword"
                },
                "response": {
                    "id": 1,
                    "username": "johndoe",
                    "email": "john@example.com",
                    "full_name": "John Doe",
                    "is_active": True,
                    "created_at": "2024-01-01T00:00:00"
                }
            },
            "get_user": {
                "method": "GET",
                "url": "/users/1",
                "response": {
                    "id": 1,
                    "username": "johndoe",
                    "email": "john@example.com",
                    "full_name": "John Doe",
                    "is_active": True,
                    "created_at": "2024-01-01T00:00:00"
                }
            }
        },
        "products": {
            "create_product": {
                "method": "POST",
                "url": "/products",
                "body": {
                    "name": "Laptop",
                    "description": "High-performance laptop",
                    "price": 999.99,
                    "category": "Electronics",
                    "tags": ["computer", "portable"]
                },
                "response": {
                    "id": 1,
                    "name": "Laptop",
                    "description": "High-performance laptop",
                    "price": 999.99,
                    "category": "Electronics",
                    "tags": ["computer", "portable"],
                    "in_stock": True,
                    "created_at": "2024-01-01T00:00:00"
                }
            }
        }
    }
    
    return examples

@app.get(
    "/docs/openapi-spec",
    tags=["documentation"],
    summary="Get OpenAPI specification",
    description="Retrieve the raw OpenAPI specification in JSON format."
)
async def get_openapi_spec():
    """Get OpenAPI specification"""
    return app.openapi()

@app.get(
    "/docs/endpoint-info",
    tags=["documentation"],
    summary="Get endpoint information",
    description="Retrieve metadata and information about all API endpoints."
)
async def get_endpoint_info():
    """Get endpoint information"""
    
    endpoint_info = []
    
    for route in app.routes:
        if hasattr(route, 'methods') and hasattr(route, 'path'):
            for method in route.methods:
                if method in ['GET', 'POST', 'PUT', 'DELETE', 'PATCH']:
                    endpoint_info.append({
                        "method": method,
                        "path": route.path,
                        "name": getattr(route, 'name', 'Unknown'),
                        "summary": getattr(route, 'summary', ''),
                        "description": getattr(route, 'description', ''),
                        "tags": getattr(route, 'tags', [])
                    })
    
    return {"endpoints": endpoint_info}

# Demo endpoints
@app.post(
    "/demo/create-sample-data",
    tags=["documentation"],
    summary="Create sample data for documentation",
    description="Create sample users and products to demonstrate API functionality."
)
async def create_sample_data():
    """Create sample data"""
    
    # Create sample users
    users = []
    user_data = [
        {"username": "alice", "email": "alice@example.com", "full_name": "Alice Smith"},
        {"username": "bob", "email": "bob@example.com", "full_name": "Bob Johnson"},
        {"username": "charlie", "email": "charlie@example.com", "full_name": "Charlie Brown"}
    ]
    
    for data in user_data:
        user_create = UserCreate(**data, password="password123")
        user = data_store.create_user(user_create)
        users.append(user)
    
    # Create sample products
    products = []
    product_data = [
        {
            "name": "Laptop",
            "description": "High-performance laptop",
            "price": 999.99,
            "category": "Electronics",
            "tags": ["computer", "portable"]
        },
        {
            "name": "Mouse",
            "description": "Wireless optical mouse",
            "price": 29.99,
            "category": "Electronics",
            "tags": ["computer", "accessory"]
        }
    ]
    
    for data in product_data:
        product_create = ProductCreate(**data)
        product = data_store.create_product(product_create)
        products.append(product)
    
    return {
        "message": "Sample data created for documentation",
        "users": len(users),
        "products": len(products),
        "next_steps": [
            "Visit /docs for interactive API documentation",
            "Visit /redoc for alternative documentation view",
            "Check /docs/documentation-examples for usage examples"
        ]
    }

@app.get("/")
async def root():
    """Root endpoint with documentation links"""
    return {
        "message": "API Documentation & OpenAPI Specification",
        "documentation": {
            "swagger_ui": "/docs",
            "redoc": "/redoc",
            "openapi_spec": "/docs/openapi-spec",
            "examples": "/docs/documentation-examples",
            "endpoint_info": "/docs/endpoint-info"
        },
        "api_categories": [category.value for category in ApiCategory],
        "features": [
            "Comprehensive OpenAPI specification",
            "Interactive Swagger UI",
            "ReDoc documentation",
            "Detailed model schemas",
            "Usage examples",
            "Custom metadata",
            "Error documentation"
        ],
        "demo": "/demo/create-sample-data",
        "endpoints": {
            "users": {
                "create": "POST /users",
                "list": "GET /users",
                "get": "GET /users/{user_id}"
            },
            "products": {
                "create": "POST /products",
                "list": "GET /products",
                "get": "GET /products/{product_id}"
            }
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
