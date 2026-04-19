"""
Complete E-commerce FastAPI Application - Day 090 Mini Project
Production-ready API showcasing all concepts from the 100-day journey
"""

from fastapi import FastAPI, Request, HTTPException, Depends, status, UploadFile, File
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.background import BackgroundTasks
from pydantic import BaseModel, EmailStr, validator
from typing import List, Optional, Dict, Any
import jwt
import bcrypt
import time
import uuid
import asyncio
import logging
import os
from datetime import datetime, timedelta
from enum import Enum
import redis
import aiofiles
from contextlib import asynccontextmanager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-here")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")

# Redis client
try:
    redis_client = redis.from_url(REDIS_URL)
    REDIS_AVAILABLE = True
except:
    REDIS_AVAILABLE = False

# Enums
class UserRole(str, Enum):
    ADMIN = "admin"
    CUSTOMER = "customer"
    MANAGER = "manager"

class OrderStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

# Pydantic Models
class UserBase(BaseModel):
    username: str
    email: EmailStr
    full_name: Optional[str] = None

class UserCreate(UserBase):
    password: str
    
    @validator('password')
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        return v

class UserResponse(UserBase):
    id: int
    role: UserRole
    created_at: datetime
    is_active: bool

class Token(BaseModel):
    access_token: str
    token_type: str
    expires_in: int

class ProductBase(BaseModel):
    name: str
    description: str
    price: float
    category_id: int
    stock_quantity: int

class ProductCreate(ProductBase):
    pass

class ProductResponse(ProductBase):
    id: int
    created_at: datetime
    updated_at: datetime
    is_active: bool

class CartItem(BaseModel):
    product_id: int
    quantity: int

class OrderCreate(BaseModel):
    items: List[CartItem]
    shipping_address: str

class OrderResponse(BaseModel):
    id: int
    user_id: int
    status: OrderStatus
    total_amount: float
    created_at: datetime
    items: List[Dict]

class ReviewCreate(BaseModel):
    product_id: int
    rating: int
    comment: str
    
    @validator('rating')
    def validate_rating(cls, v):
        if not 1 <= v <= 5:
            raise ValueError('Rating must be between 1 and 5')
        return v

# In-memory data stores (in production, use PostgreSQL)
users_db: Dict[int, Dict] = {}
products_db: Dict[int, Dict] = {}
orders_db: Dict[int, Dict] = {}
categories_db: Dict[int, Dict] = {}
reviews_db: Dict[int, Dict] = {}
carts_db: Dict[int, List[Dict]] = {}

# Initialize data
def initialize_data():
    """Initialize sample data"""
    # Categories
    categories_db[1] = {"id": 1, "name": "Electronics", "description": "Electronic devices"}
    categories_db[2] = {"id": 2, "name": "Books", "description": "Books and publications"}
    categories_db[3] = {"id": 3, "name": "Clothing", "description": "Clothing and accessories"}
    
    # Products
    products_db[1] = {
        "id": 1, "name": "Laptop", "description": "High-performance laptop",
        "price": 999.99, "category_id": 1, "stock_quantity": 50,
        "created_at": datetime.now(), "updated_at": datetime.now(), "is_active": True
    }
    products_db[2] = {
        "id": 2, "name": "Python Book", "description": "Learn Python programming",
        "price": 29.99, "category_id": 2, "stock_quantity": 100,
        "created_at": datetime.now(), "updated_at": datetime.now(), "is_active": True
    }
    
    # Admin user
    hashed_password = bcrypt.hashpw("admin123".encode('utf-8'), bcrypt.gensalt())
    users_db[1] = {
        "id": 1, "username": "admin", "email": "admin@example.com",
        "full_name": "System Admin", "password": hashed_password,
        "role": UserRole.ADMIN, "created_at": datetime.now(), "is_active": True
    }

# FastAPI app with lifespan
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting E-commerce FastAPI application")
    initialize_data()
    yield
    # Shutdown
    logger.info("Shutting down E-commerce FastAPI application")

app = FastAPI(
    title="E-Commerce API",
    description="Production-ready e-commerce API",
    version="1.0.0",
    lifespan=lifespan
)

# Middleware
app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Utility functions
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return username
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

def get_current_user(username: str = Depends(verify_token)):
    user = None
    for u in users_db.values():
        if u["username"] == username:
            user = u
            break
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user

def cache_key(prefix: str, identifier: Any) -> str:
    """Generate cache key"""
    return f"{prefix}:{identifier}"

# API Endpoints

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "E-Commerce API",
        "version": "1.0.0",
        "timestamp": datetime.now(),
        "status": "operational"
    }

@app.get("/health")
async def health_check():
    """Health check for load balancers"""
    return {
        "status": "healthy",
        "timestamp": datetime.now(),
        "redis_available": REDIS_AVAILABLE,
        "database_connected": True  # In production, check actual DB
    }

@app.post("/auth/register", response_model=UserResponse)
async def register(user: UserCreate):
    """Register new user"""
    # Check if user exists
    for u in users_db.values():
        if u["username"] == user.username or u["email"] == user.email:
            raise HTTPException(status_code=400, detail="Username or email already exists")
    
    # Create new user
    user_id = len(users_db) + 1
    hashed_password = bcrypt.hashpw(user.password.encode('utf-8'), bcrypt.gensalt())
    
    new_user = {
        "id": user_id,
        "username": user.username,
        "email": user.email,
        "full_name": user.full_name,
        "password": hashed_password,
        "role": UserRole.CUSTOMER,
        "created_at": datetime.now(),
        "is_active": True
    }
    
    users_db[user_id] = new_user
    logger.info(f"User registered: {user.username}")
    
    return new_user

@app.post("/auth/login", response_model=Token)
async def login(username: str, password: str):
    """User login"""
    # Find user
    user = None
    for u in users_db.values():
        if u["username"] == username:
            user = u
            break
    
    if not user or not bcrypt.checkpw(password.encode('utf-8'), user["password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["username"]}, expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }

@app.get("/users/me", response_model=UserResponse)
async def get_current_user_info(current_user: Dict = Depends(get_current_user)):
    """Get current user information"""
    return current_user

@app.get("/products", response_model=List[ProductResponse])
async def list_products(skip: int = 0, limit: int = 100, category_id: Optional[int] = None):
    """List products with optional filtering"""
    products = list(products_db.values())
    
    # Filter by category
    if category_id:
        products = [p for p in products if p["category_id"] == category_id]
    
    # Apply pagination
    products = products[skip:skip + limit]
    
    # Cache results
    if REDIS_AVAILABLE:
        cache_key_value = cache_key("products", f"{skip}:{limit}:{category_id}")
        redis_client.setex(cache_key_value, 300, str(products))
    
    return products

@app.get("/products/{product_id}", response_model=ProductResponse)
async def get_product(product_id: int):
    """Get product by ID"""
    if product_id not in products_db:
        raise HTTPException(status_code=404, detail="Product not found")
    
    product = products_db[product_id]
    
    # Cache product
    if REDIS_AVAILABLE:
        cache_key_value = cache_key("product", product_id)
        redis_client.setex(cache_key_value, 600, str(product))
    
    return product

@app.post("/products", response_model=ProductResponse)
async def create_product(
    product: ProductCreate,
    current_user: Dict = Depends(get_current_user)
):
    """Create new product (admin/manager only)"""
    if current_user["role"] not in [UserRole.ADMIN, UserRole.MANAGER]:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    product_id = len(products_db) + 1
    new_product = {
        "id": product_id,
        **product.dict(),
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
        "is_active": True
    }
    
    products_db[product_id] = new_product
    logger.info(f"Product created: {product.name} by {current_user['username']}")
    
    return new_product

@app.get("/cart")
async def get_cart(current_user: Dict = Depends(get_current_user)):
    """Get user's shopping cart"""
    user_id = current_user["id"]
    cart = carts_db.get(user_id, [])
    
    # Calculate totals
    total_items = sum(item["quantity"] for item in cart)
    total_amount = sum(
        products_db[item["product_id"]]["price"] * item["quantity"]
        for item in cart
        if item["product_id"] in products_db
    )
    
    return {
        "items": cart,
        "total_items": total_items,
        "total_amount": total_amount
    }

@app.post("/cart/add")
async def add_to_cart(
    product_id: int,
    quantity: int,
    current_user: Dict = Depends(get_current_user)
):
    """Add item to cart"""
    if product_id not in products_db:
        raise HTTPException(status_code=404, detail="Product not found")
    
    product = products_db[product_id]
    if product["stock_quantity"] < quantity:
        raise HTTPException(status_code=400, detail="Not enough stock")
    
    user_id = current_user["id"]
    if user_id not in carts_db:
        carts_db[user_id] = []
    
    # Check if item already in cart
    for item in carts_db[user_id]:
        if item["product_id"] == product_id:
            item["quantity"] += quantity
            break
    else:
        carts_db[user_id].append({
            "product_id": product_id,
            "quantity": quantity,
            "added_at": datetime.now()
        })
    
    return {"message": "Item added to cart"}

@app.post("/orders", response_model=OrderResponse)
async def create_order(
    order: OrderCreate,
    background_tasks: BackgroundTasks,
    current_user: Dict = Depends(get_current_user)
):
    """Create new order"""
    user_id = current_user["id"]
    
    # Validate items and calculate total
    total_amount = 0
    order_items = []
    
    for item in order.items:
        if item.product_id not in products_db:
            raise HTTPException(status_code=404, detail=f"Product {item.product_id} not found")
        
        product = products_db[item.product_id]
        if product["stock_quantity"] < item.quantity:
            raise HTTPException(status_code=400, detail=f"Not enough stock for {product.name}")
        
        item_total = product.price * item.quantity
        total_amount += item_total
        
        order_items.append({
            "product_id": item.product_id,
            "product_name": product.name,
            "quantity": item.quantity,
            "unit_price": product.price,
            "total": item_total
        })
        
        # Update stock
        product["stock_quantity"] -= item.quantity
    
    # Create order
    order_id = len(orders_db) + 1
    new_order = {
        "id": order_id,
        "user_id": user_id,
        "status": OrderStatus.PENDING,
        "total_amount": total_amount,
        "created_at": datetime.now(),
        "items": order_items,
        "shipping_address": order.shipping_address
    }
    
    orders_db[order_id] = new_order
    
    # Clear cart
    carts_db[user_id] = []
    
    # Send confirmation email (background task)
    background_tasks.add_task(send_order_confirmation, user_id, order_id)
    
    logger.info(f"Order created: {order_id} by user {user_id}")
    
    return new_order

@app.get("/orders")
async def list_orders(current_user: Dict = Depends(get_current_user)):
    """List user's orders"""
    user_id = current_user["id"]
    user_orders = [
        order for order in orders_db.values()
        if order["user_id"] == user_id
    ]
    
    return {"orders": user_orders}

@app.get("/orders/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: int,
    current_user: Dict = Depends(get_current_user)
):
    """Get order by ID"""
    if order_id not in orders_db:
        raise HTTPException(status_code=404, detail="Order not found")
    
    order = orders_db[order_id]
    
    # Check if user owns the order or is admin
    if order["user_id"] != current_user["id"] and current_user["role"] != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    return order

@app.post("/products/{product_id}/reviews")
async def create_review(
    product_id: int,
    review: ReviewCreate,
    current_user: Dict = Depends(get_current_user)
):
    """Create product review"""
    if product_id not in products_db:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Check if user already reviewed
    for r in reviews_db.values():
        if r["product_id"] == product_id and r["user_id"] == current_user["id"]:
            raise HTTPException(status_code=400, detail="You have already reviewed this product")
    
    review_id = len(reviews_db) + 1
    new_review = {
        "id": review_id,
        "product_id": product_id,
        "user_id": current_user["id"],
        "rating": review.rating,
        "comment": review.comment,
        "created_at": datetime.now()
    }
    
    reviews_db[review_id] = new_review
    logger.info(f"Review created for product {product_id} by user {current_user['id']}")
    
    return new_review

@app.get("/products/{product_id}/reviews")
async def get_product_reviews(product_id: int):
    """Get product reviews"""
    if product_id not in products_db:
        raise HTTPException(status_code=404, detail="Product not found")
    
    product_reviews = [
        review for review in reviews_db.values()
        if review["product_id"] == product_id
    ]
    
    return {"reviews": product_reviews}

@app.get("/categories")
async def list_categories():
    """List product categories"""
    return {"categories": list(categories_db.values())}

@app.get("/metrics")
async def get_metrics():
    """Application metrics"""
    import psutil
    
    return {
        "users": len(users_db),
        "products": len(products_db),
        "orders": len(orders_db),
        "reviews": len(reviews_db),
        "memory_usage": psutil.virtual_memory()._asdict(),
        "cpu_usage": psutil.cpu_percent(interval=1),
        "timestamp": datetime.now()
    }

# Background task
async def send_order_confirmation(user_id: int, order_id: int):
    """Send order confirmation email (background task)"""
    await asyncio.sleep(2)  # Simulate email sending
    logger.info(f"Order confirmation sent for order {order_id} to user {user_id}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
