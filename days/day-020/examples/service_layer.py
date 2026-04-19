"""
Example 1: Service Layer Architecture
Demonstrates proper service layer separation for business logic.
"""

from fastapi import FastAPI, HTTPException, Depends, status
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
from datetime import datetime
from enum import Enum
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
from sqlalchemy.sql import select, update, delete
import passlib.context

app = FastAPI(title="Service Layer Architecture")

# Database Setup
DATABASE_URL = "sqlite+aiosqlite:///./service_layer.db"
Base = declarative_base()

engine = create_async_engine(DATABASE_URL, echo=True)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def get_db() -> AsyncSession:
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()

# Models
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    total_amount = Column(Float, nullable=False)
    status = Column(String, default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User")

# Schemas
class UserCreate(BaseModel):
    email: EmailStr
    name: str
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    name: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class OrderCreate(BaseModel):
    total_amount: float = Field(..., gt=0)

class OrderResponse(BaseModel):
    id: int
    user_id: int
    total_amount: float
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# Service Layer
class UserService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.pwd_context = passlib.context.CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    async def create_user(self, user_data: UserCreate) -> User:
        """Create user with validation"""
        # Check if email exists
        existing = await self.db.execute(select(User).where(User.email == user_data.email))
        if existing.scalar_one_or_none():
            raise ValueError("Email already registered")
        
        # Create user
        user = User(
            email=user_data.email,
            name=user_data.name,
            password_hash=self.pwd_context.hash(user_data.password)
        )
        
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        
        return user
    
    async def get_user_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID"""
        result = await self.db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()
    
    async def get_user_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        result = await self.db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()
    
    async def list_users(self, skip: int = 0, limit: int = 10) -> List[User]:
        """List users with pagination"""
        result = await self.db.execute(
            select(User).offset(skip).limit(limit).order_by(User.created_at.desc())
        )
        return result.scalars().all()
    
    async def update_user(self, user_id: int, update_data: dict) -> Optional[User]:
        """Update user"""
        user = await self.get_user_by_id(user_id)
        if not user:
            return None
        
        # Check email uniqueness if updating
        if "email" in update_data:
            existing = await self.db.execute(
                select(User).where(User.email == update_data["email"], User.id != user_id)
            )
            if existing.scalar_one_or_none():
                raise ValueError("Email already registered")
        
        for field, value in update_data.items():
            setattr(user, field, value)
        
        await self.db.commit()
        await self.db.refresh(user)
        
        return user
    
    async def delete_user(self, user_id: int) -> bool:
        """Delete user"""
        user = await self.get_user_by_id(user_id)
        if not user:
            return False
        
        await self.db.delete(user)
        await self.db.commit()
        
        return True

class OrderService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_order(self, order_data: OrderCreate, user_id: int) -> Order:
        """Create order with business validation"""
        # Verify user exists
        user_service = UserService(self.db)
        user = await user_service.get_user_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        
        # Create order
        order = Order(
            user_id=user_id,
            total_amount=order_data.total_amount,
            status="pending"
        )
        
        self.db.add(order)
        await self.db.commit()
        await self.db.refresh(order)
        
        return order
    
    async def get_order_by_id(self, order_id: int) -> Optional[Order]:
        """Get order by ID"""
        result = await self.db.execute(select(Order).where(Order.id == order_id))
        return result.scalar_one_or_none()
    
    async def get_user_orders(self, user_id: int, skip: int = 0, limit: int = 10) -> List[Order]:
        """Get user's orders"""
        result = await self.db.execute(
            select(Order)
            .where(Order.user_id == user_id)
            .offset(skip)
            .limit(limit)
            .order_by(Order.created_at.desc())
        )
        return result.scalars().all()
    
    async def update_order_status(self, order_id: int, status: str) -> Optional[Order]:
        """Update order status"""
        order = await self.get_order_by_id(order_id)
        if not order:
            return None
        
        # Business logic for status transitions
        valid_transitions = {
            "pending": ["confirmed", "cancelled"],
            "confirmed": ["shipped", "cancelled"],
            "shipped": ["delivered"],
            "delivered": [],
            "cancelled": []
        }
        
        if status not in valid_transitions.get(order.status, []):
            raise ValueError(f"Invalid status transition from {order.status} to {status}")
        
        order.status = status
        await self.db.commit()
        await self.db.refresh(order)
        
        return order
    
    async def delete_order(self, order_id: int) -> bool:
        """Delete order"""
        order = await self.get_order_by_id(order_id)
        if not order:
            return False
        
        # Business rule: can only delete pending orders
        if order.status != "pending":
            raise ValueError("Can only delete pending orders")
        
        await self.db.delete(order)
        await self.db.commit()
        
        return True

# Business Logic Service
class BusinessService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.user_service = UserService(db)
        self.order_service = OrderService(db)
    
    async def get_user_order_summary(self, user_id: int) -> dict:
        """Get comprehensive user order summary"""
        user = await self.user_service.get_user_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        
        orders = await self.order_service.get_user_orders(user_id)
        
        total_orders = len(orders)
        total_spent = sum(order.total_amount for order in orders)
        orders_by_status = {}
        
        for order in orders:
            orders_by_status[order.status] = orders_by_status.get(order.status, 0) + 1
        
        return {
            "user": {
                "id": user.id,
                "email": user.email,
                "name": user.name
            },
            "order_summary": {
                "total_orders": total_orders,
                "total_spent": total_spent,
                "average_order_value": total_spent / total_orders if total_orders > 0 else 0,
                "orders_by_status": orders_by_status
            }
        }
    
    async def process_order_fulfillment(self, order_id: int) -> dict:
        """Process order fulfillment with business rules"""
        order = await self.order_service.get_order_by_id(order_id)
        if not order:
            raise ValueError("Order not found")
        
        # Business logic for fulfillment
        fulfillment_steps = []
        
        if order.status == "pending":
            # Confirm order
            order = await self.order_service.update_order_status(order_id, "confirmed")
            fulfillment_steps.append("Order confirmed")
        
        if order.status == "confirmed":
            # Ship order
            order = await self.order_service.update_order_status(order_id, "shipped")
            fulfillment_steps.append("Order shipped")
        
        if order.status == "shipped":
            # Deliver order
            order = await self.order_service.update_order_status(order_id, "delivered")
            fulfillment_steps.append("Order delivered")
        
        return {
            "order_id": order.id,
            "final_status": order.status,
            "fulfillment_steps": fulfillment_steps
        }

# Dependency injection for services
def get_user_service(db: AsyncSession = Depends(get_db)) -> UserService:
    return UserService(db)

def get_order_service(db: AsyncSession = Depends(get_db)) -> OrderService:
    return OrderService(db)

def get_business_service(db: AsyncSession = Depends(get_db)) -> BusinessService:
    return BusinessService(db)

# API Endpoints
@app.post("/users/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user_data: UserCreate, user_service: UserService = Depends(get_user_service)):
    """Create user via service layer"""
    try:
        user = await user_service.create_user(user_data)
        return user
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@app.get("/users/", response_model=List[UserResponse])
async def list_users(skip: int = 0, limit: int = 10, user_service: UserService = Depends(get_user_service)):
    """List users via service layer"""
    users = await user_service.list_users(skip, limit)
    return users

@app.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, user_service: UserService = Depends(get_user_service)):
    """Get user via service layer"""
    user = await user_service.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user

@app.post("/users/{user_id}/orders", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(
    order_data: OrderCreate, 
    user_id: int, 
    order_service: OrderService = Depends(get_order_service)
):
    """Create order via service layer"""
    try:
        order = await order_service.create_order(order_data, user_id)
        return order
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@app.get("/users/{user_id}/orders", response_model=List[OrderResponse])
async def get_user_orders(
    user_id: int, 
    skip: int = 0, 
    limit: int = 10, 
    order_service: OrderService = Depends(get_order_service)
):
    """Get user orders via service layer"""
    orders = await order_service.get_user_orders(user_id, skip, limit)
    return orders

@app.patch("/orders/{order_id}/status", response_model=OrderResponse)
async def update_order_status(
    order_id: int, 
    status: str, 
    order_service: OrderService = Depends(get_order_service)
):
    """Update order status via service layer"""
    try:
        order = await order_service.update_order_status(order_id, status)
        if not order:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
        return order
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

# Business logic endpoints
@app.get("/users/{user_id}/summary")
async def get_user_summary(user_id: int, business_service: BusinessService = Depends(get_business_service)):
    """Get user order summary via business service"""
    try:
        summary = await business_service.get_user_order_summary(user_id)
        return summary
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@app.post("/orders/{order_id}/fulfill")
async def fulfill_order(order_id: int, business_service: BusinessService = Depends(get_business_service)):
    """Process order fulfillment via business service"""
    try:
        result = await business_service.process_order_fulfillment(order_id)
        return result
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

# Database initialization
@app.on_event("startup")
async def startup_event():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

# Demo endpoint
@app.post("/demo/create-sample-data")
async def create_sample_data(
    user_service: UserService = Depends(get_user_service),
    order_service: OrderService = Depends(get_order_service)
):
    """Create sample data demonstrating service layer"""
    
    # Create users
    users_data = [
        UserCreate(email="alice@example.com", name="Alice", password="password123"),
        UserCreate(email="bob@example.com", name="Bob", password="password123")
    ]
    
    created_users = []
    for user_data in users_data:
        try:
            user = await user_service.create_user(user_data)
            created_users.append(user)
        except ValueError:
            pass
    
    # Create orders
    orders_data = [
        OrderCreate(total_amount=99.99),
        OrderCreate(total_amount=149.99),
        OrderCreate(total_amount=79.99)
    ]
    
    created_orders = []
    for i, order_data in enumerate(orders_data):
        if i < len(created_users):
            try:
                order = await order_service.create_order(order_data, created_users[i].id)
                created_orders.append(order)
            except ValueError:
                pass
    
    return {
        "message": "Sample data created",
        "users": len(created_users),
        "orders": len(created_orders),
        "service_layer": "Business logic properly separated"
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Service Layer Architecture",
        "layers": {
            "api": "FastAPI endpoints",
            "service": "Business logic and validation",
            "database": "SQLAlchemy models"
        },
        "benefits": [
            "Separation of concerns",
            "Reusable business logic",
            "Testable code",
            "Maintainable architecture"
        ],
        "endpoints": {
            "users": "/users/",
            "orders": "/users/{user_id}/orders",
            "business": "/users/{user_id}/summary",
            "fulfillment": "/orders/{order_id}/fulfill"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
