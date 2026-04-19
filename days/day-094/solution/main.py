"""
Core Business APIs Implementation - Day 094
Enterprise CRM, Inventory, Financial, and HR services
"""

from fastapi import FastAPI, HTTPException, Depends, Query
from pydantic import BaseModel, EmailStr
from typing import Dict, Any, List, Optional
import uuid
import time
import logging
from datetime import datetime, timedelta
from enum import Enum
import asyncio
from contextlib import asynccontextmanager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Enums
class CustomerStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    PROSPECT = "prospect"

class OpportunityStage(str, Enum):
    PROSPECTING = "prospecting"
    QUALIFICATION = "qualification"
    PROPOSAL = "proposal"
    NEGOTIATION = "negotiation"
    CLOSED_WON = "closed_won"
    CLOSED_LOST = "closed_lost"

class MovementType(str, Enum):
    IN = "in"
    OUT = "out"
    TRANSFER = "transfer"
    ADJUSTMENT = "adjustment"

class InvoiceStatus(str, Enum):
    DRAFT = "draft"
    SENT = "sent"
    PAID = "paid"
    OVERDUE = "overdue"
    CANCELLED = "cancelled"

class EmploymentType(str, Enum):
    FULL_TIME = "full_time"
    PART_TIME = "part_time"
    CONTRACT = "contract"
    INTERN = "intern"

# Pydantic Models for CRM
class CustomerBase(BaseModel):
    name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    industry: Optional[str] = None
    company_size: Optional[str] = None
    annual_revenue: Optional[float] = None

class CustomerCreate(CustomerBase):
    tenant_id: str
    status: CustomerStatus = CustomerStatus.ACTIVE
    customer_type: str = "standard"

class Customer(CustomerBase):
    id: str
    tenant_id: str
    status: CustomerStatus
    customer_type: str
    created_at: datetime
    updated_at: datetime

    created_at: datetime
    updated_at: datetime

class OpportunityBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: str = Field(..., min_length=10, max_length=1000)
    value: float = Field(..., ge=0)
    stage: OpportunityStage
    probability: float = Field(..., ge=0, le=1)
    tenant_id: str

class OpportunityCreate(OpportunityBase):
    pass

class OpportunityUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, min_length=10, max_length=1000)
    value: Optional[float] = Field(None, ge=0)
    stage: Optional[OpportunityStage] = None
    probability: Optional[float] = Field(None, ge=0, le=1)

class Opportunity(OpportunityBase):
    id: str
    created_at: datetime
    updated_at: datetime

# In-memory data stores
customers_db: Dict[str, Dict] = {}
opportunities_db: Dict[str, Dict] = {}

# Business Services
class CRMService:
    def __init__(self):
        self.customers = {}
    
    async def create_customer(
        self,
        customer_data: CustomerCreate,
        tenant_id: str
    ) -> Customer:
        """Create new customer"""
        
        customer_id = str(uuid.uuid4())
        customer = {
            "id": customer_id,
            "tenant_id": tenant_id,
            **customer_data.dict(),
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        }
        
        customers_db[customer_id] = customer
        logger.info(f"Customer created: {customer_data.name}")
        
        return Customer(**customer)
    
    async def get_customer(self, customer_id: str, tenant_id: str) -> Optional[Customer]:
        """Get customer by ID"""
        customer = customers_db.get(customer_id)
        if customer and customer["tenant_id"] != tenant_id:
            return None
        
        return Customer(**customer) if customer else None
    
    async def update_customer(
        self,
        customer_id: str,
        tenant_id: str,
        customer_data: CustomerUpdate
    ) -> Optional[Customer]:
        """Update customer"""
        
        customer = customers_db.get(customer_id)
        if not customer or customer["tenant_id"] != tenant_id:
            return None
        
        update_data = customer_data.dict(exclude_unset=True)
        customer.update(update_data)
        customer["updated_at"] = datetime.now()
        
        logger.info(f"Customer updated: {customer['name']}")
        return Customer(**customer)
    
    async def delete_customer(self, customer_id: str, tenant_id: str) -> bool:
        """Delete customer"""
        
        if customer_id in customers_db:
            customer = customers_db[customer_id]
            if customer["tenant_id"] == tenant_id:
                del customers_db[customer_id]
                logger.info(f"Customer deleted: {customer['name']}")
                return True
        
        return False
    
    async def create_opportunity(
        self,
        opportunity_data: OpportunityCreate,
        tenant_id: str
    ) -> Opportunity:
        """Create new opportunity"""
        
        opportunity_id = str(uuid.uuid4())
        opportunity = {
            "id": opportunity_id,
            "tenant_id": tenant_id,
            **opportunity_data.dict(),
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        }
        
        opportunities_db[opportunity_id] = opportunity
        logger.info(f"Opportunity created: {opportunity_data.title}")
        
        return Opportunity(**opportunity)
    
    async def get_opportunity(self, opportunity_id: str, tenant_id: str) -> Optional[Opportunity]:
        """Get opportunity by ID"""
        opportunity = opportunities_db.get(opportunity_id)
        if opportunity and opportunity["tenant_id"] != tenant_id:
            return None
        
        return Opportunity(**opportunity) if opportunity else None
    
    async def update_opportunity(
        self,
        opportunity_id: str,
        tenant_id: str,
        opportunity_data: OpportunityUpdate
    ) -> Optional[Opportunity]:
        """Update opportunity"""
        
        opportunity = opportunities_db.get(opportunity_id)
        if not opportunity or opportunity["tenant_id"] != tenant_id:
            return None
        
        update_data = opportunity_data.dict(exclude_unset=True)
        opportunity.update(update_data)
        opportunity["updated_at"] = datetime.now()
        
        logger.info(f"Opportunity updated: {opportunity['title']}")
        return Opportunity(**opportunity)
    
    async def delete_opportunity(self, opportunity_id: str, tenant_id: str) -> bool:
        """Delete opportunity"""
        
        if opportunity_id in opportunities_db:
            opportunity = opportunities_db[opportunity_id]
            if opportunity["tenant_id"] == tenant_id:
                del opportunities_db[opportunity_id]
                logger.info(f"Opportunity deleted: {opportunity['title']}")
                return True
        
        return False

# Initialize CRM service
crm_service = CRMService()

# FastAPI app
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting CRM Service")
    await initialize_sample_data()
    yield
    logger.info("Shutting down CRM Service")

app = FastAPI(
    title="CRM Service",
    description="Enterprise Customer Relationship Management",
    version="1.0.0",
    lifespan=lifespan
)

# Initialize sample data
async def initialize_sample_data():
    """Initialize sample CRM data"""
    tenant_id = str(uuid.uuid4())
    
    # Sample customers
    customers = [
        {
            "id": str(uuid.uuid4()),
            "tenant_id": tenant_id,
            "name": "Acme Corporation",
            "email": "contact@acme.com",
            "phone": "+1-555-0123",
            "company": "Acme Corp",
            "status": CustomerStatus.ACTIVE,
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        },
        {
            "id": str(uuid.uuid4()),
            "tenant_id": tenant_id,
            "name": "Tech Solutions Inc",
            "email": "info@techsolutions.com",
            "phone": "+1-555-0456",
            "company": "Tech Solutions",
            "status": CustomerStatus.PROSPECT,
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        }
    ]
    
    for customer in customers:
        customers_db[customer["id"]] = customer
    
    # Sample opportunities
    opportunities = [
        {
            "id": str(uuid.uuid4()),
            "tenant_id": tenant_id,
            "title": "Enterprise ERP Implementation",
            "description": "Complete ERP system deployment",
            "value": 500000.0,
            "stage": OpportunityStage.PROPOSAL,
            "probability": 0.8,
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        }
    ]
    
    for opportunity in opportunities:
        opportunities_db[opportunity["id"]] = opportunity

# API Endpoints

@app.get("/")
async def root():
    """CRM service overview"""
    return {
        "service": "CRM Service",
        "version": "1.0.0",
        "capabilities": [
            "Customer management",
            "Opportunity tracking",
            "Sales pipeline management",
            "Customer analytics"
        ],
        "timestamp": datetime.now()
    }

@app.get("/health")
async def health_check():
    """CRM service health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.now(),
        "customers": len(customers_db),
        "opportunities": len(opportunities_db)
    }

@app.post("/customers", response_model=Customer)
async def create_customer(customer_data: CustomerCreate, tenant_id: str = Query(...)):
    """Create new customer"""
    return await crm_service.create_customer(customer_data, tenant_id)

@app.get("/customers/{customer_id}")
async def get_customer(customer_id: str, tenant_id: str = Query(...)):
    """Get customer by ID"""
    customer = await crm_service.get_customer(customer_id, tenant_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    return customer

@app.put("/customers/{customer_id}")
async def update_customer(
    customer_id: str,
    customer_data: CustomerUpdate,
    tenant_id: str = Query(...)
):
    """Update customer"""
    customer = await crm_service.update_customer(customer_id, tenant_id, customer_data)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    return customer

@app.delete("/customers/{customer_id}")
async def delete_customer(customer_id: str, tenant_id: str = Query(...)):
    """Delete customer"""
    success = await crm_service.delete_customer(customer_id, tenant_id)
    if not success:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    return {"message": "Customer deleted successfully"}

@app.get("/customers")
async def list_customers(tenant_id: str = Query(...)):
    """List all customers"""
    customers = [
        Customer(**customer)
        for customer in customers_db.values()
        if customer["tenant_id"] == tenant_id
    ]
    
    return {"customers": customers}

@app.post("/opportunities", response_model=Opportunity)
async def create_opportunity(opportunity_data: OpportunityCreate, tenant_id: str = Query(...)):
    """Create new opportunity"""
    return await crm_service.create_opportunity(opportunity_data, tenant_id)

@app.get("/opportunities/{opportunity_id}")
async def get_opportunity(opportunity_id: str, tenant_id: str = Query(...)):
    """Get opportunity by ID"""
    opportunity = await crm_service.get_opportunity(opportunity_id, tenant_id)
    if not opportunity:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    
    return opportunity

@app.put("/opportunities/{opportunity_id}")
async def update_opportunity(
    opportunity_id: str,
    opportunity_data: OpportunityUpdate,
    tenant_id: str = Query(...)
):
    """Update opportunity"""
    opportunity = await crm_service.update_opportunity(opportunity_id, tenant_id, opportunity_data)
    if not opportunity:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    
    return opportunity

@app.delete("/opportunities/{opportunity_id}")
async def delete_opportunity(opportunity_id: str, tenant_id: str = Query(...)):
    """Delete opportunity"""
    success = await crm_service.delete_opportunity(opportunity_id, tenant_id)
    if not success:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    
    return {"message": "Opportunity deleted successfully"}

@app.get("/opportunities")
async def list_opportunities(tenant_id: str = Query(...)):
    """List all opportunities"""
    opportunities = [
        Opportunity(**opportunity)
        for opportunity in opportunities_db.values()
        if opportunity["tenant_id"] == tenant_id
    ]
    
    return {"opportunities": opportunities}

@app.get("/analytics/sales")
async def get_sales_analytics(tenant_id: str = Query(...)):
    """Get sales analytics"""
    
    # Get tenant's opportunities
    tenant_opportunities = [
        opp for opp in opportunities_db.values()
        if opp["tenant_id"] == tenant_id
    ]
    
    # Calculate analytics
    total_value = sum(opp["value"] for opp in tenant_opportunities)
    avg_probability = sum(opp["probability"] for opp in tenant_opportunities) / len(tenant_opportunities) if tenant_opportunities else 0
    
    # Stage distribution
    stage_counts = {}
    for opp in tenant_opportunities:
        stage = opp["stage"]
        stage_counts[stage] = stage_counts.get(stage, 0) + 1
    ]
    
    if active_only:
        products = [p for p in products if p.is_active and not p.is_discontinued]
    
    return products[skip:skip + limit]

@app.post("/inventory/products", response_model=Product)
async def create_product(product_data: ProductCreate):
    """Create new product"""
    product_id = str(uuid.uuid4())
    product = {
        "id": product_id,
        **product_data.dict(),
        "created_at": datetime.now(),
        "updated_at": datetime.now()
    }
    
    products_db[product_id] = product
    logger.info(f"Product created: {product_data.name}")
    
    return Product(**product)

@app.post("/inventory/stock-movements", response_model=StockMovement)
async def create_stock_movement(movement_data: StockMovementCreate):
    """Create stock movement"""
    movement_id = str(uuid.uuid4())
    movement = {
        "id": movement_id,
        **movement_data.dict(),
        "created_at": datetime.now()
    }
    
    stock_movements_db[movement_id] = movement
    
    # Update product stock
    product = products_db.get(movement_data.product_id)
    if product:
        if movement_data.movement_type == MovementType.IN:
            product["current_stock"] += movement_data.quantity
        elif movement_data.movement_type == MovementType.OUT:
            product["current_stock"] -= movement_data.quantity
        product["updated_at"] = datetime.now()
    
    logger.info(f"Stock movement created: {movement_data.movement_type} - {movement_data.quantity}")
    
    return StockMovement(**movement)

@app.get("/inventory/low-stock/{tenant_id}")
async def get_low_stock_products(tenant_id: str):
    """Get products with low stock"""
    products = [
        Product(**product)
        for product in products_db.values()
        if product["tenant_id"] == tenant_id
        and product["current_stock"] <= product["reorder_point"]
    ]
    
    return {"low_stock_products": products}

# Financial Endpoints

@app.get("/financial/invoices", response_model=List[Invoice])
async def list_invoices(
    tenant_id: str = Query(...),
    skip: int = 0,
    limit: int = 100,
    status: Optional[InvoiceStatus] = None
):
    """List invoices with filtering"""
    invoices = [
        Invoice(**invoice)
        for invoice in invoices_db.values()
        if invoice["tenant_id"] == tenant_id
    ]
    
    if status:
        invoices = [i for i in invoices if i.status == status]
    
    return invoices[skip:skip + limit]

@app.post("/financial/invoices", response_model=Invoice)
async def create_invoice(invoice_data: InvoiceCreate):
    """Create new invoice"""
    invoice_id = str(uuid.uuid4())
    invoice = {
        "id": invoice_id,
        **invoice_data.dict(),
        "line_items": [],
        "created_at": datetime.now(),
        "updated_at": datetime.now()
    }
    
    invoices_db[invoice_id] = invoice
    logger.info(f"Invoice created: {invoice_data.invoice_number}")
    
    return Invoice(**invoice)

@app.get("/financial/revenue/{tenant_id}")
async def get_revenue_analytics(tenant_id: str, days: int = 30):
    """Get revenue analytics"""
    cutoff_date = datetime.now() - timedelta(days=days)
    
    invoices = [
        invoice for invoice in invoices_db.values()
        if invoice["tenant_id"] == tenant_id
        and invoice["status"] in [InvoiceStatus.PAID, InvoiceStatus.SENT]
        and invoice["created_at"] >= cutoff_date
    ]
    
    total_revenue = sum(invoice["total_amount"] for invoice in invoices)
    
    return {
        "period_days": days,
        "total_revenue": total_revenue,
        "invoice_count": len(invoices),
        "average_invoice_value": total_revenue / len(invoices) if invoices else 0
    }

# HR Endpoints

@app.get("/hr/employees", response_model=List[Employee])
async def list_employees(
    tenant_id: str = Query(...),
    skip: int = 0,
    limit: int = 100,
    department_id: Optional[str] = None,
    employment_type: Optional[EmploymentType] = None
):
    """List employees with filtering"""
    employees = [
        Employee(**employee)
        for employee in employees_db.values()
        if employee["tenant_id"] == tenant_id
    ]
    
    if department_id:
        employees = [e for e in employees if e.department_id == department_id]
    
    if employment_type:
        employees = [e for e in employees if e.employment_type == employment_type]
    
    return employees[skip:skip + limit]

@app.post("/hr/employees", response_model=Employee)
async def create_employee(employee_data: EmployeeCreate):
    """Create new employee"""
    employee_id = str(uuid.uuid4())
    employee = {
        "id": employee_id,
        **employee_data.dict(),
        "created_at": datetime.now(),
        "updated_at": datetime.now()
    }
    
    employees_db[employee_id] = employee
    logger.info(f"Employee created: {employee_data.first_name} {employee_data.last_name}")
    
    return Employee(**employee)

@app.get("/hr/headcount/{tenant_id}")
async def get_headcount_analytics(tenant_id: str):
    """Get headcount analytics"""
    employees = [
        employee for employee in employees_db.values()
        if employee["tenant_id"] == tenant_id
        and employee["employment_status"] == "active"
    ]
    
    employment_types = {}
    for emp_type in EmploymentType:
        count = len([e for e in employees if e["employment_type"] == emp_type])
        employment_types[emp_type.value] = count
    
    return {
        "total_employees": len(employees),
        "by_employment_type": employment_types,
        "as_of": datetime.now()
    }

# General Business Analytics

@app.get("/business/analytics/{tenant_id}")
async def get_business_analytics(tenant_id: str):
    """Get comprehensive business analytics"""
    
    # CRM Analytics
    customers = [c for c in customers_db.values() if c["tenant_id"] == tenant_id]
    opportunities = [o for o in opportunities_db.values() if o["tenant_id"] == tenant_id]
    
    # Inventory Analytics
    products = [p for p in products_db.values() if p["tenant_id"] == tenant_id]
    low_stock_count = len([p for p in products if p["current_stock"] <= p["reorder_point"]])
    
    # Financial Analytics
    invoices = [i for i in invoices_db.values() if i["tenant_id"] == tenant_id]
    total_revenue = sum(i["total_amount"] for i in invoices if i["status"] == InvoiceStatus.PAID)
    
    # HR Analytics
    employees = [e for e in employees_db.values() if e["tenant_id"] == tenant_id]
    active_employees = [e for e in employees if e["employment_status"] == "active"]
    
    return {
        "crm": {
            "total_customers": len(customers),
            "active_opportunities": len([o for o in opportunities if o["stage"] not in [OpportunityStage.CLOSED_WON, OpportunityStage.CLOSED_LOST]]),
            "pipeline_value": sum(o.get("value", 0) for o in opportunities if o["stage"] not in [OpportunityStage.CLOSED_WON, OpportunityStage.CLOSED_LOST])
        },
        "inventory": {
            "total_products": len(products),
            "low_stock_items": low_stock_count,
            "total_inventory_value": sum(p["current_stock"] * p.get("selling_price", 0) for p in products)
        },
        "financial": {
            "total_invoices": len(invoices),
            "paid_invoices": len([i for i in invoices if i["status"] == InvoiceStatus.PAID]),
            "total_revenue": total_revenue,
            "outstanding_amount": sum(i["total_amount"] for i in invoices if i["payment_status"] == "unpaid")
        },
        "hr": {
            "total_employees": len(employees),
            "active_employees": len(active_employees),
            "total_payroll": sum(e.get("salary", 0) for e in active_employees)
        },
        "timestamp": datetime.now()
    }

@app.get("/")
async def root():
    """Business APIs overview"""
    return {
        "service": "Core Business APIs",
        "version": "1.0.0",
        "modules": ["CRM", "Inventory", "Financial", "HR"],
        "features": [
            "Customer relationship management",
            "Inventory tracking",
            "Financial invoicing",
            "Employee management",
            "Business analytics"
        ],
        "timestamp": datetime.now()
    }

@app.get("/health")
async def health_check():
    """Health check for all business services"""
    return {
        "status": "healthy",
        "timestamp": datetime.now(),
        "services": {
            "crm": "operational",
            "inventory": "operational",
            "financial": "operational",
            "hr": "operational"
        },
        "data": {
            "customers": len(customers_db),
            "products": len(products_db),
            "invoices": len(invoices_db),
            "employees": len(employees_db)
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
