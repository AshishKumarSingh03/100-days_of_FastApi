# Day 058 - Service Layer Architecture

🎯 **Objective**
Design clean service layers that encapsulate business logic and coordinate between repositories and controllers.

📚 **Concepts Covered**
- Service layer responsibilities
- Business logic encapsulation
- Transaction management
- Event emission
- Service composition
- Error handling strategies

## Implementation

**Service Structure:**
```python
class UserService:
    def __init__(
        self,
        user_repo: UserRepository,
        email_service: EmailService,
        cache: CacheService
    ):
        self.user_repo = user_repo
        self.email_service = email_service
        self.cache = cache
    
    async def register_user(self, data: UserCreate) -> UserResponse:
        # Validate business rules
        existing = await self.user_repo.get_by_email(data.email)
        if existing:
            raise BusinessRuleError("Email already registered")
        
        # Create user
        user_data = {
            **data.dict(),
            "password": hash_password(data.password)
        }
        user = await self.user_repo.create(user_data)
        
        # Send welcome email (async)
        asyncio.create_task(
            self.email_service.send_welcome_email(user.email)
        )
        
        # Invalidate cache
        await self.cache.invalidate_pattern("users:*")
        
        return UserResponse.from_orm(user)
    
    async def update_profile(
        self, 
        user_id: int, 
        data: UserUpdate
    ) -> UserResponse:
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundError("User not found")
        
        # Business rule: Can't change email to existing one
        if data.email and data.email != user.email:
            existing = await self.user_repo.get_by_email(data.email)
            if existing:
                raise BusinessRuleError("Email already in use")
        
        # Update with audit
        update_data = {
            **data.dict(exclude_unset=True),
            "updated_at": datetime.utcnow(),
            "updated_by": get_current_user_id()
        }
        
        updated_user = await self.user_repo.update(user_id, update_data)
        
        # Emit domain event
        await emit_event("user.updated", {
            "user_id": user.id,
            "changes": update_data
        })
        
        return UserResponse.from_orm(updated_user)
```

**Service Composition:**
```python
class OrderService:
    def __init__(
        self,
        order_repo: OrderRepository,
        user_service: UserService,
        product_service: ProductService,
        payment_service: PaymentService,
        notification_service: NotificationService
    ):
        self.order_repo = order_repo
        self.user_service = user_service
        self.product_service = product_service
        self.payment_service = payment_service
        self.notification_service = notification_service
    
    async def place_order(self, data: OrderCreate) -> OrderResponse:
        # Validate user exists
        user = await self.user_service.get_user(data.user_id)
        
        # Validate products available
        for item in data.items:
            product = await self.product_service.check_availability(
                item.product_id, 
                item.quantity
            )
        
        # Process payment
        payment = await self.payment_service.charge(
            user_id=user.id,
            amount=data.total_amount,
            payment_method=data.payment_method
        )
        
        # Create order
        order = await self.order_repo.create({
            **data.dict(),
            "payment_id": payment.id,
            "status": "confirmed"
        })
        
        # Send confirmation
        await self.notification_service.send_order_confirmation(
            user.email, 
            order
        )
        
        return OrderResponse.from_orm(order)
```

🔍 **Real-World Context**
Microservices coordination, complex business workflows, transaction orchestration, domain-driven design
