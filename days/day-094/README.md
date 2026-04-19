# Day 094 - Core Business APIs Implementation

## **Objective**
Implement the core business logic APIs for the enterprise ERP system including CRM, Inventory, Financial, and HR modules with proper data models, business logic, and integration patterns.

## **Business Module Architecture**

### Service Communication Pattern
```
[API Gateway] -> [CRM Service] -> [Database]
               -> [Inventory Service] -> [Database]
               -> [Financial Service] -> [Database]
               -> [HR Service] -> [Database]
               -> [Shared Services] -> [Redis/Elasticsearch]
```

### Data Flow Architecture
```
[Client Request] -> [Authentication] -> [Business Logic] -> [Data Validation] -> [Database Operations] -> [Response]
                                    |
                                    v
                            [Event Publishing] -> [Analytics Service]
```

## **CRM Service Implementation**

### Customer Management
```python
# services/crm-service/app/models/customer.py
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Numeric, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime

class Customer(Base):
    __tablename__ = "customers"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    
    # Basic Information
    name = Column(String(255), nullable=False)
    email = Column(String(255))
    phone = Column(String(50))
    website = Column(String(255))
    
    # Address Information
    billing_address = Column(Text)
    shipping_address = Column(Text)
    city = Column(String(100))
    state = Column(String(100))
    country = Column(String(100))
    postal_code = Column(String(20))
    
    # Business Information
    industry = Column(String(100))
    company_size = Column(String(50))  # small, medium, large, enterprise
    annual_revenue = Column(Numeric(15, 2))
    
    # Status and Classification
    status = Column(String(50), default="active")  # active, inactive, prospect
    customer_type = Column(String(50), default="standard")  # standard, premium, enterprise
    lead_source = Column(String(100))  # website, referral, cold_call, etc.
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    assigned_to = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    
    # Relationships
    contacts = relationship("Contact", back_populates="customer")
    opportunities = relationship("Opportunity", back_populates="customer")
    interactions = relationship("CustomerInteraction", back_populates="customer")

class Contact(Base):
    __tablename__ = "contacts"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.id"), nullable=False)
    
    # Contact Information
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(255))
    phone = Column(String(50))
    mobile = Column(String(50))
    title = Column(String(100))
    department = Column(String(100))
    
    # Contact Details
    is_primary = Column(Boolean, default=False)
    is_decision_maker = Column(Boolean, default=False)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    customer = relationship("Customer", back_populates="contacts")

class Opportunity(Base):
    __tablename__ = "opportunities"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.id"), nullable=False)
    
    # Opportunity Details
    name = Column(String(255), nullable=False)
    description = Column(Text)
    value = Column(Numeric(15, 2))
    currency = Column(String(3), default="USD")
    
    # Sales Process
    stage = Column(String(50), default="prospecting")  # prospecting, qualification, proposal, negotiation, closed_won, closed_lost
    probability = Column(Numeric(5, 2))  # 0-100
    expected_close_date = Column(DateTime)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    assigned_to = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    
    customer = relationship("Customer", back_populates="opportunities")
```

### CRM Business Logic
```python
# services/crm-service/app/services/crm_service.py
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from app.models.customer import Customer, Contact, Opportunity
from app.schemas.crm import CustomerCreate, ContactCreate, OpportunityCreate
from datetime import datetime, timedelta
import uuid

class CRMService:
    def __init__(self, db: Session):
        self.db = db
    
    async def create_customer(
        self,
        customer_data: CustomerCreate,
        tenant_id: str,
        created_by: str
    ) -> Customer:
        """Create new customer"""
        
        # Check for duplicate email/phone within tenant
        existing = self.db.query(Customer).filter(
            and_(
                Customer.tenant_id == tenant_id,
                or_(
                    Customer.email == customer_data.email,
                    Customer.phone == customer_data.phone
                )
            )
        ).first()
        
        if existing:
            raise ValueError("Customer with this email or phone already exists")
        
        customer = Customer(
            tenant_id=tenant_id,
            **customer_data.dict(),
            created_by=created_by
        )
        
        self.db.add(customer)
        self.db.commit()
        self.db.refresh(customer)
        
        # Publish event for analytics
        await self._publish_customer_event("customer_created", customer)
        
        return customer
    
    async def update_customer(
        self,
        customer_id: str,
        customer_data: Dict[str, Any],
        tenant_id: str
    ) -> Customer:
        """Update customer information"""
        
        customer = self.db.query(Customer).filter(
            and_(
                Customer.id == customer_id,
                Customer.tenant_id == tenant_id
            )
        ).first()
        
        if not customer:
            raise ValueError("Customer not found")
        
        # Update fields
        for field, value in customer_data.items():
            if hasattr(customer, field):
                setattr(customer, field, value)
        
        customer.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(customer)
        
        # Publish event
        await self._publish_customer_event("customer_updated", customer)
        
        return customer
    
    async def get_customers(
        self,
        tenant_id: str,
        skip: int = 0,
        limit: int = 100,
        status: Optional[str] = None,
        customer_type: Optional[str] = None,
        search: Optional[str] = None
    ) -> List[Customer]:
        """Get customers with filtering"""
        
        query = self.db.query(Customer).filter(Customer.tenant_id == tenant_id)
        
        # Apply filters
        if status:
            query = query.filter(Customer.status == status)
        
        if customer_type:
            query = query.filter(Customer.customer_type == customer_type)
        
        if search:
            search_pattern = f"%{search}%"
            query = query.filter(
                or_(
                    Customer.name.ilike(search_pattern),
                    Customer.email.ilike(search_pattern),
                    Customer.phone.ilike(search_pattern)
                )
            )
        
        customers = query.offset(skip).limit(limit).all()
        
        return customers
    
    async def create_opportunity(
        self,
        opportunity_data: OpportunityCreate,
        tenant_id: str,
        created_by: str
    ) -> Opportunity:
        """Create new sales opportunity"""
        
        # Validate customer exists
        customer = self.db.query(Customer).filter(
            and_(
                Customer.id == opportunity_data.customer_id,
                Customer.tenant_id == tenant_id
            )
        ).first()
        
        if not customer:
            raise ValueError("Customer not found")
        
        opportunity = Opportunity(
            tenant_id=tenant_id,
            **opportunity_data.dict(),
            created_by=created_by
        )
        
        self.db.add(opportunity)
        self.db.commit()
        self.db.refresh(opportunity)
        
        # Publish event
        await self._publish_opportunity_event("opportunity_created", opportunity)
        
        return opportunity
    
    async def get_sales_pipeline(
        self,
        tenant_id: str
    ) -> Dict[str, Any]:
        """Get sales pipeline analytics"""
        
        pipeline_data = self.db.query(
            Opportunity.stage,
            func.count(Opportunity.id).label('count'),
            func.sum(Opportunity.value).label('total_value')
        ).filter(
            and_(
                Opportunity.tenant_id == tenant_id,
                Opportunity.stage.in_(['prospecting', 'qualification', 'proposal', 'negotiation'])
            )
        ).group_by(Opportunity.stage).all()
        
        # Convert to dict
        pipeline = {
            stage: {
                "count": count,
                "total_value": float(total_value) if total_value else 0
            }
            for stage, count, total_value in pipeline_data
        }
        
        # Calculate conversion rates
        total_won = self.db.query(Opportunity).filter(
            and_(
                Opportunity.tenant_id == tenant_id,
                Opportunity.stage == 'closed_won',
                Opportunity.created_at >= datetime.utcnow() - timedelta(days=90)
            )
        ).count()
        
        total_lost = self.db.query(Opportunity).filter(
            and_(
                Opportunity.tenant_id == tenant_id,
                Opportunity.stage == 'closed_lost',
                Opportunity.created_at >= datetime.utcnow() - timedelta(days=90)
            )
        ).count()
        
        conversion_rate = (total_won / (total_won + total_lost) * 100) if (total_won + total_lost) > 0 else 0
        
        return {
            "pipeline": pipeline,
            "metrics": {
                "conversion_rate": conversion_rate,
                "total_won": total_won,
                "total_lost": total_lost
            }
        }
    
    async def _publish_customer_event(self, event_type: str, customer: Customer):
        """Publish customer event to message queue"""
        event_data = {
            "event_type": event_type,
            "customer_id": str(customer.id),
            "tenant_id": str(customer.tenant_id),
            "customer_name": customer.name,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # In production, publish to Kafka/RabbitMQ
        logger.info(f"Publishing customer event: {event_type} - {customer.name}")
    
    async def _publish_opportunity_event(self, event_type: str, opportunity: Opportunity):
        """Publish opportunity event to message queue"""
        event_data = {
            "event_type": event_type,
            "opportunity_id": str(opportunity.id),
            "customer_id": str(opportunity.customer_id),
            "tenant_id": str(opportunity.tenant_id),
            "value": float(opportunity.value) if opportunity.value else 0,
            "stage": opportunity.stage,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # In production, publish to Kafka/RabbitMQ
        logger.info(f"Publishing opportunity event: {event_type} - {opportunity.name}")
```

## **Inventory Service Implementation**

### Product Management
```python
# services/inventory-service/app/models/product.py
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Numeric, Boolean, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime

class Product(Base):
    __tablename__ = "products"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    
    # Basic Information
    sku = Column(String(100), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    category_id = Column(UUID(as_uuid=True), ForeignKey("categories.id"))
    
    # Pricing
    cost_price = Column(Numeric(10, 2))
    selling_price = Column(Numeric(10, 2))
    currency = Column(String(3), default="USD")
    
    # Inventory
    current_stock = Column(Integer, default=0)
    minimum_stock = Column(Integer, default=0)
    maximum_stock = Column(Integer)
    reorder_point = Column(Integer, default=0)
    reorder_quantity = Column(Integer, default=0)
    
    # Physical Attributes
    weight = Column(Numeric(8, 3))  # kg
    dimensions = Column(String(100))  # LxWxH
    unit_of_measure = Column(String(20), default="each")
    
    # Status
    is_active = Column(Boolean, default=True)
    is_discontinued = Column(Boolean, default=False)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    
    # Relationships
    category = relationship("Category", back_populates="products")
    stock_movements = relationship("StockMovement", back_populates="product")
    inventory_adjustments = relationship("InventoryAdjustment", back_populates="product")

class StockMovement(Base):
    __tablename__ = "stock_movements"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    
    # Movement Details
    movement_type = Column(String(50), nullable=False)  # in, out, transfer, adjustment
    quantity = Column(Integer, nullable=False)
    reference_type = Column(String(50))  # purchase_order, sales_order, adjustment, transfer
    reference_id = Column(UUID(as_uuid=True))
    
    # Location Information
    from_location = Column(String(100))
    to_location = Column(String(100))
    
    # Reason and Notes
    reason = Column(String(255))
    notes = Column(Text)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    
    product = relationship("Product", back_populates="stock_movements")

class Category(Base):
    __tablename__ = "categories"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    
    name = Column(String(255), nullable=False)
    description = Column(Text)
    parent_id = Column(UUID(as_uuid=True), ForeignKey("categories.id"))
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    parent = relationship("Category", remote_side=[id])
    children = relationship("Category")
    products = relationship("Product", back_populates="category")
```

## **Financial Service Implementation**

### Invoice Management
```python
# services/financial-service/app/models/invoice.py
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Numeric, Boolean, Integer
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime

class Invoice(Base):
    __tablename__ = "invoices"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.id"), nullable=False)
    
    # Invoice Details
    invoice_number = Column(String(50), unique=True, nullable=False)
    issue_date = Column(DateTime, default=datetime.utcnow)
    due_date = Column(DateTime, nullable=False)
    
    # Financial Details
    subtotal = Column(Numeric(12, 2), nullable=False)
    tax_amount = Column(Numeric(12, 2), default=0)
    total_amount = Column(Numeric(12, 2), nullable=False)
    currency = Column(String(3), default="USD")
    
    # Status
    status = Column(String(50), default="draft")  # draft, sent, paid, overdue, cancelled
    payment_status = Column(String(50), default="unpaid")  # unpaid, partially_paid, paid, overdue
    
    # Payment Information
    payment_terms = Column(String(100))
    payment_method = Column(String(50))
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    
    # Relationships
    customer = relationship("Customer")
    line_items = relationship("InvoiceLineItem", back_populates="invoice")
    payments = relationship("Payment", back_populates="invoice")

class InvoiceLineItem(Base):
    __tablename__ = "invoice_line_items"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    invoice_id = Column(UUID(as_uuid=True), ForeignKey("invoices.id"), nullable=False)
    
    # Item Details
    description = Column(String(255), nullable=False)
    quantity = Column(Numeric(10, 2), nullable=False)
    unit_price = Column(Numeric(10, 2), nullable=False)
    discount_amount = Column(Numeric(10, 2), default=0)
    tax_rate = Column(Numeric(5, 2), default=0)
    line_total = Column(Numeric(12, 2), nullable=False)
    
    # References
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"))
    service_id = Column(UUID(as_uuid=True), ForeignKey("services.id"))
    
    invoice = relationship("Invoice", back_populates="line_items")

class Payment(Base):
    __tablename__ = "payments"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    invoice_id = Column(UUID(as_uuid=True), ForeignKey("invoices.id"), nullable=False)
    
    # Payment Details
    amount = Column(Numeric(12, 2), nullable=False)
    payment_date = Column(DateTime, default=datetime.utcnow)
    payment_method = Column(String(50), nullable=False)  # cash, card, bank_transfer, check
    
    # Transaction Information
    transaction_id = Column(String(255))
    reference_number = Column(String(255))
    
    # Status
    status = Column(String(50), default="pending")  # pending, completed, failed, refunded
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    
    invoice = relationship("Invoice", back_populates="payments")
```

## **HR Service Implementation**

### Employee Management
```python
# services/hr-service/app/models/employee.py
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Numeric, Boolean, Date, Integer
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime, date

class Employee(Base):
    __tablename__ = "employees"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    
    # Personal Information
    employee_number = Column(String(50), unique=True, nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(255), nullable=False)
    phone = Column(String(50))
    
    # Employment Details
    hire_date = Column(Date, nullable=False)
    termination_date = Column(Date)
    employment_type = Column(String(50), nullable=False)  # full_time, part_time, contract, intern
    employment_status = Column(String(50), default="active")  # active, terminated, on_leave
    
    # Position Information
    department_id = Column(UUID(as_uuid=True), ForeignKey("departments.id"))
    position_id = Column(UUID(as_uuid=True), ForeignKey("positions.id"))
    manager_id = Column(UUID(as_uuid=True), ForeignKey("employees.id"))
    
    # Compensation
    salary = Column(Numeric(12, 2))
    pay_frequency = Column(String(50))  # hourly, weekly, bi_weekly, monthly, annual
    currency = Column(String(3), default="USD")
    
    # Benefits
    benefits_package_id = Column(UUID(as_uuid=True), ForeignKey("benefits_packages.id"))
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User")
    department = relationship("Department", back_populates="employees")
    position = relationship("Position", back_populates="employees")
    manager = relationship("Employee", remote_side=[id])
    direct_reports = relationship("Employee", remote_side=[manager_id])
    time_off_requests = relationship("TimeOffRequest", back_populates="employee")
    performance_reviews = relationship("PerformanceReview", back_populates="employee")

class Department(Base):
    __tablename__ = "departments"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    
    name = Column(String(255), nullable=False)
    description = Column(Text)
    manager_id = Column(UUID(as_uuid=True), ForeignKey("employees.id"))
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    employees = relationship("Employee", back_populates="department")

class Position(Base):
    __tablename__ = "positions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    
    title = Column(String(255), nullable=False)
    description = Column(Text)
    level = Column(String(50))  # junior, senior, lead, manager, director, executive
    department_id = Column(UUID(as_uuid=True), ForeignKey("departments.id"))
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    employees = relationship("Employee", back_populates="position")
```

## **Real-World Context**
Enterprise business APIs must handle complex business logic, data relationships, and integration requirements while maintaining data consistency and performance across multiple services.

## **Learning Outcomes**
- Complex business logic implementation
- Multi-service data modeling
- Event-driven architecture patterns
- Business analytics and reporting
- Enterprise data relationships
