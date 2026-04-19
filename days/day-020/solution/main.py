"""
Day 020 Solution: Mini Project - User & Orders API with Database
Complete e-commerce backend with PostgreSQL, SQLAlchemy, and proper architecture.
"""

from fastapi import FastAPI, HTTPException, Depends, status
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
from datetime import datetime
from enum import Enum
import asyncio
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
from sqlalchemy.sql import select, update, delete
import passlib.context

app = FastAPI(
    title="E-commerce API",
    description="Complete user and orders management system",
    version="1.0.0"
)

# Database Configuration
DATABASE_URL = "sqlite+aiosqlite:///./ecommerce.db"  # Using SQLite for demo, would be PostgreSQL in production

# SQLAlchemy Setup
Base = declarative_base()

engine = create_async_engine(
    DATABASE_URL,
    echo=True,
    future=True
)

async_session = async_sessionmaker(
    engine, 
    class_=AsyncSession, 
    expire_on_commit=False
)

# Dependency
async def get_db() -> AsyncSession:
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()

# Password hashing
pwd_context = passlib.context.CryptContext(schemes=["bcrypt"], deprecated="auto")

# Enums
class OrderStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

# Database Models
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    orders = relationship("Order", back_populates="user", cascade="all, delete-orphan")

class Order(Base):
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(String, default=OrderStatus.PENDING.value)
    total_amount = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="orders")
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")

class OrderItem(Base):
    __tablename__ = "order_items"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    product_name = Column(String, nullable=False)
    quantity = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)
    
    # Relationships
    order = relationship("Order", back_populates="items")

# Pydantic Schemas
class UserBase(BaseModel):
    email: EmailStr
    name: str = Field(..., min_length=1, max_length=100)

class UserCreate(UserBase):
    password: str = Field(..., min_length=8)

class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None

class UserResponse(UserBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class UserWithOrders(UserResponse):
    orders: List["OrderResponse"] = []
    
    class Config:
        from_attributes = True

class OrderItemBase(BaseModel):
    product_name: str = Field(..., min_length=1, max_length=200)
    quantity: int = Field(..., gt=0)
    price: float = Field(..., gt=0)

class OrderItemCreate(OrderItemBase):
    pass

class OrderItemResponse(OrderItemBase):
    id: int
    order_id: int
    
    class Config:
        from_attributes = True

class OrderBase(BaseModel):
    status: OrderStatus = OrderStatus.PENDING

class OrderCreate(OrderBase):
    items: List[OrderItemCreate] = Field(..., min_items=1)

class OrderUpdate(BaseModel):
    status: Optional[OrderStatus] = None

class OrderResponse(OrderBase):
    id: int
    user_id: int
    total_amount: float
    created_at: datetime
    updated_at: datetime
    items: List[OrderItemResponse] = []
    
    class Config:
        from_attributes = True

# Services
class UserService:
    @staticmethod
    async def create_user(user_data: UserCreate, db: AsyncSession) -> User:
        # Check if email already exists
        result = await db.execute(select(User).where(User.email == user_data.email))
        existing_user = result.scalar_one_or_none()
        
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Create user
        password_hash = pwd_context.hash(user_data.password)
        user = User(
            email=user_data.email,
            name=user_data.name,
            password_hash=password_hash
        )
        
        db.add(user)
        await db.commit()
        await db.refresh(user)
        
        return user
    
    @staticmethod
    async def get_user(user_id: int, db: AsyncSession) -> Optional[User]:
        result = await db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()
    
    @staticmethod
    async def get_user_by_email(email: str, db: AsyncSession) -> Optional[User]:
        result = await db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()
    
    @staticmethod
    async def get_users(skip: int, limit: int, db: AsyncSession) -> List[User]:
        result = await db.execute(
            select(User).offset(skip).limit(limit).order_by(User.created_at.desc())
        )
        return result.scalars().all()
    
    @staticmethod
    async def update_user(user_id: int, user_update: UserUpdate, db: AsyncSession) -> Optional[User]:
        user = await UserService.get_user(user_id, db)
        if not user:
            return None
        
        update_data = user_update.model_dump(exclude_unset=True)
        
        # Check email uniqueness if updating email
        if "email" in update_data:
            result = await db.execute(
                select(User).where(User.email == update_data["email"], User.id != user_id)
            )
            if result.scalar_one_or_none():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already registered"
                )
        
        for field, value in update_data.items():
            setattr(user, field, value)
        
        await db.commit()
        await db.refresh(user)
        
        return user
    
    @staticmethod
    async def delete_user(user_id: int, db: AsyncSession) -> bool:
        user = await UserService.get_user(user_id, db)
        if not user:
            return False
        
        await db.delete(user)
        await db.commit()
        
        return True
    
    @staticmethod
    async def get_user_with_orders(user_id: int, db: AsyncSession) -> Optional[User]:
        user = await UserService.get_user(user_id, db)
        if user:
            await db.refresh(user, attribute_names=['orders'])
        return user

class OrderService:
    @staticmethod
    async def create_order(order_data: OrderCreate, user_id: int, db: AsyncSession) -> Order:
        # Verify user exists
        user = await UserService.get_user(user_id, db)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Calculate total amount
        total_amount = sum(item.price * item.quantity for item in order_data.items)
        
        # Create order with items
        async with db.begin():
            order = Order(
                user_id=user_id,
                status=order_data.status.value,
                total_amount=total_amount
            )
            db.add(order)
            
            # Add order items
            for item_data in order_data.items:
                item = OrderItem(
                    order_id=order.id,
                    product_name=item_data.product_name,
                    quantity=item_data.quantity,
                    price=item_data.price
                )
                db.add(item)
        
        await db.refresh(order)
        await db.refresh(order, attribute_names=['items'])
        
        return order
    
    @staticmethod
    async def get_order(order_id: int, db: AsyncSession) -> Optional[Order]:
        result = await db.execute(select(Order).where(Order.id == order_id))
        order = result.scalar_one_or_none()
        
        if order:
            await db.refresh(order, attribute_names=['items'])
        
        return order
    
    @staticmethod
    async def get_user_orders(user_id: int, skip: int, limit: int, db: AsyncSession) -> List[Order]:
        result = await db.execute(
            select(Order)
            .where(Order.user_id == user_id)
            .offset(skip)
            .limit(limit)
            .order_by(Order.created_at.desc())
        )
        orders = result.scalars().all()
        
        # Load items for each order
        for order in orders:
            await db.refresh(order, attribute_names=['items'])
        
        return orders
    
    @staticmethod
    async def get_orders(skip: int, limit: int, db: AsyncSession) -> List[Order]:
        result = await db.execute(
            select(Order).offset(skip).limit(limit).order_by(Order.created_at.desc())
        )
        orders = result.scalars().all()
        
        # Load items for each order
        for order in orders:
            await db.refresh(order, attribute_names=['items'])
        
        return orders
    
    @staticmethod
    async def update_order(order_id: int, order_update: OrderUpdate, db: AsyncSession) -> Optional[Order]:
        order = await OrderService.get_order(order_id, db)
        if not order:
            return None
        
        update_data = order_update.model_dump(exclude_unset=True)
        
        for field, value in update_data.items():
            setattr(order, field, value)
        
        await db.commit()
        await db.refresh(order)
        
        return order
    
    @staticmethod
    async def delete_order(order_id: int, db: AsyncSession) -> bool:
        order = await OrderService.get_order(order_id, db)
        if not order:
            return False
        
        await db.delete(order)
        await db.commit()
        
        return True

# API Endpoints
@app.post("/users/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    """Create a new user"""
    user = await UserService.create_user(user_data, db)
    return user

@app.get("/users/", response_model=List[UserResponse])
async def list_users(skip: int = 0, limit: int = 10, db: AsyncSession = Depends(get_db)):
    """List all users with pagination"""
    users = await UserService.get_users(skip, limit, db)
    return users

@app.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, db: AsyncSession = Depends(get_db)):
    """Get user by ID"""
    user = await UserService.get_user(user_id, db)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user

@app.get("/users/{user_id}/orders", response_model=List[OrderResponse])
async def get_user_orders(
    user_id: int, 
    skip: int = 0, 
    limit: int = 10, 
    db: AsyncSession = Depends(get_db)
):
    """Get all orders for a user"""
    # Verify user exists
    user = await UserService.get_user(user_id, db)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    
    orders = await OrderService.get_user_orders(user_id, skip, limit, db)
    return orders

@app.get("/users/{user_id}/with-orders", response_model=UserWithOrders)
async def get_user_with_orders(user_id: int, db: AsyncSession = Depends(get_db)):
    """Get user with all their orders"""
    user = await UserService.get_user_with_orders(user_id, db)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user

@app.patch("/users/{user_id}", response_model=UserResponse)
async def update_user(user_id: int, user_update: UserUpdate, db: AsyncSession = Depends(get_db)):
    """Update user information"""
    user = await UserService.update_user(user_id, user_update, db)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user

@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: int, db: AsyncSession = Depends(get_db)):
    """Delete user (and all their orders)"""
    success = await UserService.delete_user(user_id, db)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

@app.post("/users/{user_id}/orders", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(
    order_data: OrderCreate, 
    user_id: int, 
    db: AsyncSession = Depends(get_db)
):
    """Create a new order for a user"""
    order = await OrderService.create_order(order_data, user_id, db)
    return order

@app.get("/orders/", response_model=List[OrderResponse])
async def list_orders(skip: int = 0, limit: int = 10, db: AsyncSession = Depends(get_db)):
    """List all orders with pagination"""
    orders = await OrderService.get_orders(skip, limit, db)
    return orders

@app.get("/orders/{order_id}", response_model=OrderResponse)
async def get_order(order_id: int, db: AsyncSession = Depends(get_db)):
    """Get order by ID"""
    order = await OrderService.get_order(order_id, db)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    return order

@app.patch("/orders/{order_id}", response_model=OrderResponse)
async def update_order(order_id: int, order_update: OrderUpdate, db: AsyncSession = Depends(get_db)):
    """Update order status"""
    order = await OrderService.update_order(order_id, order_update, db)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    return order

@app.delete("/orders/{order_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_order(order_id: int, db: AsyncSession = Depends(get_db)):
    """Delete order"""
    success = await OrderService.delete_order(order_id, db)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

# Health and Stats endpoints
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.utcnow()}

@app.get("/stats")
async def get_stats(db: AsyncSession = Depends(get_db)):
    """Get system statistics"""
    # Count users
    users_result = await db.execute(select(User))
    user_count = len(users_result.scalars().all())
    
    # Count orders
    orders_result = await db.execute(select(Order))
    order_count = len(orders_result.scalars().all())
    
    # Count orders by status
    status_result = await db.execute(
        select(Order.status, func.count(Order.id)).group_by(Order.status)
    )
    orders_by_status = dict(status_result.all())
    
    return {
        "users": user_count,
        "orders": order_count,
        "orders_by_status": orders_by_status,
        "timestamp": datetime.utcnow()
    }

# Database initialization
@app.on_event("startup")
async def startup_event():
    """Initialize database tables"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

# Demo endpoints
@app.post("/demo/create-sample-data")
async def create_sample_data(db: AsyncSession = Depends(get_db)):
    """Create sample users and orders for demonstration"""
    
    # Create sample users
    users_data = [
        UserCreate(
            email="alice@example.com",
            name="Alice Johnson",
            password="password123"
        ),
        UserCreate(
            email="bob@example.com",
            name="Bob Smith",
            password="password123"
        ),
        UserCreate(
            email="charlie@example.com",
            name="Charlie Brown",
            password="password123"
        )
    ]
    
    created_users = []
    for user_data in users_data:
        try:
            user = await UserService.create_user(user_data, db)
            created_users.append(user)
        except HTTPException:
            pass  # User might already exist
    
    # Create sample orders
    orders_data = [
        OrderCreate(
            status=OrderStatus.DELIVERED,
            items=[
                OrderItemCreate(product_name="Laptop", quantity=1, price=999.99),
                OrderItemCreate(product_name="Mouse", quantity=2, price=29.99)
            ]
        ),
        OrderCreate(
            status=OrderStatus.SHIPPED,
            items=[
                OrderItemCreate(product_name="Keyboard", quantity=1, price=79.99),
                OrderItemCreate(product_name="Monitor", quantity=1, price=299.99)
            ]
        ),
        OrderCreate(
            status=OrderStatus.PENDING,
            items=[
                OrderItemCreate(product_name="Webcam", quantity=1, price=49.99),
                OrderItemCreate(product_name="Headphones", quantity=1, price=89.99)
            ]
        )
    ]
    
    created_orders = []
    for i, order_data in enumerate(orders_data):
        if i < len(created_users):
            try:
                order = await OrderService.create_order(order_data, created_users[i].id, db)
                created_orders.append(order)
            except HTTPException:
                pass  # Order might already exist
    
    return {
        "message": "Sample data created successfully",
        "users_created": len(created_users),
        "orders_created": len(created_orders),
        "user_ids": [user.id for user in created_users],
        "order_ids": [order.id for order in created_orders]
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "E-commerce API with User & Orders Management",
        "features": [
            "User management with authentication",
            "Order management with items",
            "Database relationships",
            "Async operations",
            "Proper error handling",
            "Data validation"
        ],
        "endpoints": {
            "users": {
                "create": "POST /users/",
                "list": "GET /users/",
                "get": "GET /users/{user_id}",
                "get_with_orders": "GET /users/{user_id}/with-orders",
                "get_orders": "GET /users/{user_id}/orders",
                "update": "PATCH /users/{user_id}",
                "delete": "DELETE /users/{user_id}"
            },
            "orders": {
                "create": "POST /users/{user_id}/orders",
                "list": "GET /orders/",
                "get": "GET /orders/{order_id}",
                "update": "PATCH /orders/{order_id}",
                "delete": "DELETE /orders/{order_id}"
            },
            "system": {
                "health": "GET /health",
                "stats": "GET /stats",
                "demo": "POST /demo/create-sample-data"
            }
        },
        "database": "PostgreSQL/SQLite with SQLAlchemy",
        "architecture": "Service layer pattern with proper separation of concerns"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
