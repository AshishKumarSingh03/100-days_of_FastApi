"""
Day 039 Solution: Data Validation & Serialization
Demonstrates advanced data validation and serialization techniques.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, validator, root_validator
from typing import List, Optional, Dict, Any, Union
from datetime import datetime, date
from enum import Enum
import re

app = FastAPI(
    title="Data Validation & Serialization",
    description="Advanced data validation and serialization demonstration",
    version="1.0.0"
)

# Enums
class UserRole(str, Enum):
    ADMIN = "admin"
    MODERATOR = "moderator"
    USER = "user"
    GUEST = "guest"

class AccountStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    PENDING = "pending"

# Advanced Validation Models
class Address(BaseModel):
    street: str = Field(..., min_length=5, max_length=100)
    city: str = Field(..., min_length=2, max_length=50)
    state: str = Field(..., min_length=2, max_length=50)
    postal_code: str = Field(..., regex=r'^\d{5}(-\d{4})?$')
    country: str = Field(default="US", min_length=2, max_length=2)
    
    @validator('postal_code')
    def validate_postal_code(cls, v):
        if not re.match(r'^\d{5}(-\d{4})?$', v):
            raise ValueError('Invalid postal code format')
        return v

class PhoneNumber(BaseModel):
    type: str = Field(..., regex=r'^(home|mobile|work)$')
    number: str = Field(..., regex=r'^\+?1?-?\.?\s?\(?(\d{3})\)?[-.\s]?(\d{3})[-.\s]?(\d{4})$')
    
    @validator('number')
    def format_phone_number(cls, v):
        # Remove all non-digit characters
        digits = re.sub(r'\D', '', v)
        
        # Format as (XXX) XXX-XXXX
        if len(digits) == 10:
            return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"
        elif len(digits) == 11 and digits[0] == '1':
            return f"+1 ({digits[1:4]}) {digits[4:7]}-{digits[7:]}"
        else:
            raise ValueError('Invalid phone number format')

class User(BaseModel):
    id: Optional[int] = None
    username: str = Field(..., min_length=3, max_length=50, regex=r'^[a-zA-Z0-9_]+$')
    email: str = Field(..., regex=r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
    full_name: str = Field(..., min_length=1, max_length=100)
    role: UserRole = UserRole.USER
    status: AccountStatus = AccountStatus.PENDING
    birth_date: Optional[date] = None
    address: Optional[Address] = None
    phone_numbers: List[PhoneNumber] = []
    website: Optional[str] = None
    bio: Optional[str] = Field(None, max_length=500)
    created_at: Optional[datetime] = None
    
    @validator('email')
    def email_must_be_valid(cls, v):
        if '@' not in v or '.' not in v.split('@')[-1]:
            raise ValueError('Invalid email address')
        return v.lower()
    
    @validator('username')
    def username_must_be_unique(cls, v):
        # In real implementation, check against database
        forbidden_names = ['admin', 'root', 'system', 'api']
        if v.lower() in forbidden_names:
            raise ValueError(f'Username "{v}" is not allowed')
        return v.lower()
    
    @validator('birth_date')
    def birth_date_not_in_future(cls, v):
        if v and v > date.today():
            raise ValueError('Birth date cannot be in the future')
        return v
    
    @validator('website')
    def validate_website(cls, v):
        if v:
            if not (v.startswith('http://') or v.startswith('https://')):
                v = f'https://{v}'
            if not re.match(r'^https?://[^\s/$.?#].[^\s]*$', v):
                raise ValueError('Invalid website URL')
        return v
    
    @root_validator
    def validate_user_consistency(cls, values):
        # Cross-field validation
        role = values.get('role')
        status = values.get('status')
        
        if role == UserRole.ADMIN and status == AccountStatus.PENDING:
            values['status'] = AccountStatus.ACTIVE
        
        if status == AccountStatus.SUSPENDED and role == UserRole.ADMIN:
            raise ValueError('Admin users cannot be suspended')
        
        return values

class Product(BaseModel):
    id: Optional[int] = None
    name: str = Field(..., min_length=1, max_length=100)
    description: str = Field(..., min_length=10, max_length=1000)
    price: float = Field(..., gt=0, le=10000)
    discount_price: Optional[float] = None
    sku: str = Field(..., regex=r'^[A-Z]{2,4}-\d{4,6}$')
    category: str = Field(..., min_length=1, max_length=50)
    tags: List[str] = Field(default=[], max_items=10)
    weight: Optional[float] = Field(None, gt=0, le=1000)
    dimensions: Optional[Dict[str, float]] = None
    in_stock: bool = True
    stock_quantity: int = Field(default=0, ge=0)
    created_at: Optional[datetime] = None
    
    @validator('discount_price')
    def discount_price_less_than_regular(cls, v, values):
        if v is not None and 'price' in values and v >= values['price']:
            raise ValueError('Discount price must be less than regular price')
        return v
    
    @validator('sku')
    def sku_must_be_unique(cls, v):
        # In real implementation, check against database
        return v.upper()
    
    @validator('tags')
    def validate_tags(cls, v):
        if v:
            v = [tag.lower().strip() for tag in v if tag.strip()]
            if len(set(v)) != len(v):
                raise ValueError('Tags must be unique')
        return v
    
    @validator('dimensions')
    def validate_dimensions(cls, v):
        if v:
            required_keys = ['length', 'width', 'height']
            if not all(key in v for key in required_keys):
                raise ValueError(f'Dimensions must include: {", ".join(required_keys)}')
            
            for key, value in v.items():
                if value <= 0:
                    raise ValueError(f'Dimension {key} must be positive')
        return v

class Order(BaseModel):
    id: Optional[int] = None
    user_id: int = Field(..., gt=0)
    items: List[Dict[str, Any]] = Field(..., min_items=1)
    shipping_address: Address
    billing_address: Optional[Address] = None
    payment_method: str = Field(..., regex=r'^(credit_card|paypal|bank_transfer)$')
    status: str = Field(default="pending", regex=r'^(pending|processing|shipped|delivered|cancelled)$')
    total_amount: Optional[float] = None
    tax_amount: Optional[float] = None
    shipping_cost: float = Field(default=0.0, ge=0)
    notes: Optional[str] = Field(None, max_length=1000)
    created_at: Optional[datetime] = None
    
    @validator('items')
    def validate_order_items(cls, v):
        for item in v:
            if 'product_id' not in item or 'quantity' not in item or 'price' not in item:
                raise ValueError('Each item must have product_id, quantity, and price')
            
            if item['quantity'] <= 0:
                raise ValueError('Item quantity must be positive')
            
            if item['price'] <= 0:
                raise ValueError('Item price must be positive')
        
        return v
    
    @validator('billing_address', pre=True, always=True)
    def set_billing_address(cls, v, values):
        if v is None and 'shipping_address' in values:
            return values['shipping_address']
        return v
    
    @root_validator
    def calculate_totals(cls, values):
        items = values.get('items', [])
        shipping_cost = values.get('shipping_cost', 0)
        
        # Calculate subtotal
        subtotal = sum(item['quantity'] * item['price'] for item in items)
        
        # Calculate tax (8.25%)
        tax_rate = 0.0825
        tax_amount = subtotal * tax_rate
        
        # Calculate total
        total_amount = subtotal + tax_amount + shipping_cost
        
        values['subtotal'] = subtotal
        values['tax_amount'] = tax_amount
        values['total_amount'] = total_amount
        
        return values

# Validation Service
class ValidationService:
    def __init__(self):
        self.validation_rules = {}
        self.validation_history = []
    
    def add_validation_rule(self, name: str, rule_func):
        """Add custom validation rule"""
        self.validation_rules[name] = rule_func
    
    def validate_custom(self, data: Dict[str, Any], rules: List[str]) -> Dict[str, Any]:
        """Validate data with custom rules"""
        errors = {}
        warnings = {}
        
        for rule_name in rules:
            if rule_name in self.validation_rules:
                try:
                    result = self.validation_rules[rule_name](data)
                    if isinstance(result, dict):
                        if 'errors' in result:
                            errors.update(result['errors'])
                        if 'warnings' in result:
                            warnings.update(result['warnings'])
                except Exception as e:
                    errors[rule_name] = str(e)
        
        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings
        }
    
    def log_validation(self, model_name: str, data: Dict[str, Any], result: Dict[str, Any]):
        """Log validation result"""
        self.validation_history.append({
            'timestamp': datetime.now(),
            'model': model_name,
            'data': data,
            'result': result
        })

# Initialize validation service
validation_service = ValidationService()

# Add custom validation rules
def validate_business_rules(data: Dict[str, Any]) -> Dict[str, Any]:
    """Custom business rule validation"""
    errors = {}
    warnings = {}
    
    # Check if user is trying to register with suspicious email
    if 'email' in data:
        email_domains = ['tempmail.com', 'throwaway.email', '10minutemail.com']
        domain = data['email'].split('@')[-1]
        if domain in email_domains:
            warnings['email'] = 'Temporary email detected'
    
    # Check for weak password indicators
    if 'password' in data:
        password = data['password']
        if len(password) < 8:
            errors['password'] = 'Password must be at least 8 characters'
        elif not re.search(r'[A-Z]', password):
            warnings['password'] = 'Password should contain uppercase letters'
        elif not re.search(r'\d', password):
            warnings['password'] = 'Password should contain numbers'
    
    return {'errors': errors, 'warnings': warnings}

def validate_data_consistency(data: Dict[str, Any]) -> Dict[str, Any]:
    """Data consistency validation"""
    errors = {}
    warnings = {}
    
    # Check for logical inconsistencies
    if 'role' in data and 'permissions' in data:
        if data['role'] == 'guest' and data['permissions']:
            warnings['permissions'] = 'Guest users typically have no permissions'
    
    if 'status' in data and 'last_login' in data:
        if data['status'] == 'inactive' and data['last_login']:
            if (datetime.now() - data['last_login']).days < 30:
                warnings['status'] = 'Recently active user marked as inactive'
    
    return {'errors': errors, 'warnings': warnings}

validation_service.add_validation_rule('business_rules', validate_business_rules)
validation_service.add_validation_rule('data_consistency', validate_data_consistency)

# API Endpoints
@app.post("/users", response_model=User)
async def create_user(user_data: dict):
    """Create user with comprehensive validation"""
    try:
        # Pydantic validation
        user = User(**user_data)
        
        # Custom validation
        custom_result = validation_service.validate_custom(user_data, ['business_rules', 'data_consistency'])
        
        if not custom_result['valid']:
            raise HTTPException(status_code=400, detail=custom_result['errors'])
        
        # Log validation
        validation_service.log_validation('User', user_data, custom_result)
        
        return user
    
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

@app.post("/products", response_model=Product)
async def create_product(product_data: dict):
    """Create product with advanced validation"""
    try:
        product = Product(**product_data)
        
        # Custom validation
        custom_result = validation_service.validate_custom(product_data, ['business_rules'])
        
        if not custom_result['valid']:
            raise HTTPException(status_code=400, detail=custom_result['errors'])
        
        # Log validation
        validation_service.log_validation('Product', product_data, custom_result)
        
        return product
    
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

@app.post("/orders", response_model=Order)
async def create_order(order_data: dict):
    """Create order with complex validation"""
    try:
        order = Order(**order_data)
        
        # Custom validation
        custom_result = validation_service.validate_custom(order_data, ['data_consistency'])
        
        if not custom_result['valid']:
            raise HTTPException(status_code=400, detail=custom_result['errors'])
        
        # Log validation
        validation_service.log_validation('Order', order_data, custom_result)
        
        return order
    
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

@app.post("/validate/custom")
async def custom_validation(data: dict, rules: List[str]):
    """Perform custom validation"""
    result = validation_service.validate_custom(data, rules)
    return result

@app.get("/validation/history")
async def get_validation_history(limit: int = 50):
    """Get validation history"""
    return {
        "history": validation_service.validation_history[-limit:],
        "total_validations": len(validation_service.validation_history)
    }

# Demo endpoints
@app.post("/demo/validation-examples")
async def demonstrate_validation():
    """Demonstrate various validation scenarios"""
    
    examples = {}
    
    # Valid user
    valid_user = {
        "username": "john_doe",
        "email": "john@example.com",
        "full_name": "John Doe",
        "role": "user",
        "birth_date": "1990-01-01",
        "address": {
            "street": "123 Main St",
            "city": "Anytown",
            "state": "CA",
            "postal_code": "12345",
            "country": "US"
        },
        "phone_numbers": [
            {"type": "mobile", "number": "555-123-4567"}
        ],
        "website": "example.com"
    }
    
    try:
        user = User(**valid_user)
        examples["valid_user"] = {"status": "valid", "data": user.dict()}
    except Exception as e:
        examples["valid_user"] = {"status": "error", "error": str(e)}
    
    # Invalid user (multiple errors)
    invalid_user = {
        "username": "ab",  # Too short
        "email": "invalid-email",  # Invalid format
        "full_name": "",  # Empty
        "birth_date": "2050-01-01",  # Future date
        "address": {
            "street": "123",  # Too short
            "city": "",  # Empty
            "state": "C",  # Too short
            "postal_code": "abcde"  # Invalid format
        }
    }
    
    try:
        user = User(**invalid_user)
        examples["invalid_user"] = {"status": "valid", "data": user.dict()}
    except Exception as e:
        examples["invalid_user"] = {"status": "error", "error": str(e)}
    
    # Valid product
    valid_product = {
        "name": "Laptop",
        "description": "High-performance laptop for professionals",
        "price": 999.99,
        "discount_price": 899.99,
        "sku": "ELEC-12345",
        "category": "Electronics",
        "tags": ["computer", "portable"],
        "weight": 2.5,
        "dimensions": {"length": 14, "width": 10, "height": 1},
        "stock_quantity": 10
    }
    
    try:
        product = Product(**valid_product)
        examples["valid_product"] = {"status": "valid", "data": product.dict()}
    except Exception as e:
        examples["valid_product"] = {"status": "error", "error": str(e)}
    
    # Invalid product
    invalid_product = {
        "name": "",  # Empty
        "description": "Short",  # Too short
        "price": -10,  # Negative
        "discount_price": 1000,  # Higher than regular price
        "sku": "invalid-sku",  # Invalid format
        "dimensions": {"length": -1, "width": 10}  # Missing height
    }
    
    try:
        product = Product(**invalid_product)
        examples["invalid_product"] = {"status": "valid", "data": product.dict()}
    except Exception as e:
        examples["invalid_product"] = {"status": "error", "error": str(e)}
    
    return {
        "message": "Validation examples",
        "examples": examples
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Data Validation & Serialization",
        "features": [
            "Field-level validation",
            "Cross-field validation",
            "Custom validation rules",
            "Nested model validation",
            "Conditional validation",
            "Data transformation",
            "Error handling",
            "Validation history"
        ],
        "endpoints": {
            "users": "POST /users",
            "products": "POST /products",
            "orders": "POST /orders",
            "custom_validation": "POST /validate/custom",
            "validation_history": "GET /validation/history"
        },
        "demo": "/demo/validation-examples",
        "validation_types": {
            "pydantic": "Built-in Pydantic validators",
            "custom": "Business logic validators",
            "cross_field": "Multi-field consistency checks",
            "nested": "Nested object validation"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
