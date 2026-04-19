# Day 020 - Tasks

## 🎯 Mini Project: E-Commerce Orders API

Build a complete backend system for managing users and their orders.

---

## Task 1: Project Setup

Set up the foundation:

1. Create project directory structure
2. Set up virtual environment
3. Install dependencies:
   ```bash
   pip install fastapi uvicorn sqlalchemy[asyncio] \
               asyncpg alembic pydantic pydantic-settings \
               passlib[bcrypt] python-jose[cryptography]
   ```
4. Create `.env` file with DATABASE_URL
5. Initialize Alembic

---

## Task 2: Database Models

Define your schema:

**User Model:**
```python
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship
    orders = relationship("Order", back_populates="user", cascade="all, delete-orphan")
```

**Order Model:**
```python
class Order(Base):
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    status = Column(String, default='pending')
    total_amount = Column(Numeric(10, 2))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="orders")
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
```

**OrderItem Model:**
```python
class OrderItem(Base):
    __tablename__ = "order_items"
    
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False)
    product_name = Column(String, nullable=False)
    quantity = Column(Integer, default=1)
    price = Column(Numeric(10, 2), nullable=False)
    
    order = relationship("Order", back_populates="items")
```

3. Create migration: `alembic revision --autogenerate -m "Initial schema"`
4. Apply: `alembic upgrade head`

---

## Task 3: Pydantic Schemas

Create validation schemas:

**User Schemas:**
```python
class UserBase(BaseModel):
    email: EmailStr
    name: str

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True
```

**Order Schemas:**
```python
class OrderItemCreate(BaseModel):
    product_name: str
    quantity: int = 1
    price: float

class OrderCreate(BaseModel):
    items: List[OrderItemCreate]

class OrderItemResponse(OrderItemCreate):
    id: int
    
    class Config:
        from_attributes = True

class OrderResponse(BaseModel):
    id: int
    status: str
    total_amount: float
    created_at: datetime
    items: List[OrderItemResponse]
    
    class Config:
        from_attributes = True
```

---

## Task 4: Service Layer

Implement business logic:

**User Service:**
```python
class UserService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_user(self, user: UserCreate) -> User:
        # Hash password
        # Create user
        # Return user
        pass
    
    async def get_user(self, user_id: int) -> User | None:
        return await self.db.get(User, user_id)
```

**Order Service:**
```python
class OrderService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_order(
        self, 
        user_id: int, 
        order: OrderCreate
    ) -> Order:
        async with db.begin():
            total = sum(item.price * item.quantity for item in order.items)
            
            new_order = Order(
                user_id=user_id,
                total_amount=total,
                items=[
                    OrderItem(**item.model_dump()) 
                    for item in order.items
                ]
            )
            db.add(new_order)
        
        return new_order
```

---

## Task 5: API Routers

Build the endpoints:

**Users Router:**
```python
router = APIRouter(prefix="/users", tags=["Users"])

@router.post("/", response_model=UserResponse, status_code=201)
async def register_user(user: UserCreate, service: UserService = Depends()):
    return await service.create_user(user)

@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, service: UserService = Depends()):
    user = await service.get_user(user_id)
    if not user:
        raise HTTPException(404, "User not found")
    return user

@router.get("/{user_id}/orders", response_model=List[OrderResponse])
async def get_user_orders(
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    # Get user's orders with items
    pass
```

**Orders Router:**
```python
router = APIRouter(prefix="/orders", tags=["Orders"])

@router.post("/", response_model=OrderResponse, status_code=201)
async def create_order(
    order: OrderCreate,
    user_id: int,  # From auth token
    service: OrderService = Depends()
):
    return await service.create_order(user_id, order)

@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(order_id: int, service: OrderService = Depends()):
    pass

@router.patch("/{order_id}/status", response_model=OrderResponse)
async def update_order_status(
    order_id: int,
    status: str,
    service: OrderService = Depends()
):
    pass
```

---

## Task 6: Testing & Documentation

Polish your API:

1. Test all endpoints via Swagger UI
2. Verify database relationships work correctly
3. Test cascade deletes (delete user → orders deleted)
4. Add request/response examples to docs
5. Test error scenarios

---

## 🧪 Final Requirements

**Your API must have:**

✅ **Database:**
- PostgreSQL with async connection
- Proper foreign key constraints
- Cascade deletes configured
- Indexes on query fields

✅ **Functionality:**
- User registration with password hashing
- Create orders with multiple items
- View user's order history
- Update order status
- Calculate order totals automatically

✅ **Code Quality:**
- Modular structure (routers, services, schemas)
- Proper error handling
- Type hints throughout
- Dependency injection pattern

✅ **Documentation:**
- Clear endpoint descriptions
- Request/response examples
- Error response documentation

---

## 🚀 Advanced Challenges

1. **Authentication**: Add JWT auth to protect user-specific routes
2. **Inventory Check**: Validate products exist before creating order
3. **Email Notifications**: Send order confirmation email (background task)
4. **Pagination**: Paginate order lists
5. **Filtering**: Filter orders by status, date range
6. **Analytics**: Endpoint showing order statistics per user

**Example Advanced Feature:**
```python
@app.get("/analytics/user/{user_id}")
async def get_user_analytics(user_id: int):
    """Return user's order statistics"""
    return {
        "total_orders": ...,
        "total_spent": ...,
        "average_order_value": ...,
        "most_recent_order": ...
    }
```

---

## Submission Checklist

- [ ] All models created with proper relationships
- [ ] Migrations run successfully
- [ ] All CRUD operations working
- [ ] Service layer implements business logic
- [ ] Routers handle HTTP layer only
- [ ] Tested all endpoints
- [ ] Error handling in place
- [ ] Code is well-structured and documented

**🎉 Phase 2 Complete!**

**Next Day:** Phase 3 begins - JWT Authentication Fundamentals
