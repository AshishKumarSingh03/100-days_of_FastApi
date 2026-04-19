"""
Day 062 Solution: Advanced API Data Validation
Demonstrates sophisticated data validation patterns and custom validators.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import re

app = FastAPI(
    title="Advanced API Data Validation",
    description="Sophisticated data validation patterns and custom validators demonstration",
    version="1.0.0"
)

# Enums
class ValidationType(str, Enum):
    FIELD_LEVEL = "field_level"
    CROSS_FIELD = "cross_field"
    BUSINESS_RULE = "business_rule"
    CUSTOM = "custom"
    CONDITIONAL = "conditional"

class ValidationSeverity(str, Enum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"

# Models
class ValidationRule(BaseModel):
    id: str
    name: str
    description: str
    validation_type: ValidationType
    field_path: str
    rule_definition: Dict[str, Any]
    error_message: str
    severity: ValidationSeverity
    enabled: bool = True

class ValidationResult(BaseModel):
    is_valid: bool
    errors: List[Dict[str, Any]] = []
    warnings: List[Dict[str, Any]] = []
    field_path: str
    value: Any
    rule_name: Optional[str] = None

class User(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str
    age: int = Field(..., ge=18, le=120)
    password: str = Field(..., min_length=8)
    confirm_password: str
    phone: Optional[str] = None
    website: Optional[str] = None
    tags: List[str] = []
    
    @validator('email')
    def validate_email(cls, v):
        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_regex, v):
            raise ValueError('Invalid email format')
        return v.lower()
    
    @validator('password')
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not re.search(r'\d', v):
            raise ValueError('Password must contain at least one digit')
        return v
    
    @validator('confirm_password')
    def validate_passwords_match(cls, v, values):
        if 'password' in values and v != values['password']:
            raise ValueError('Passwords do not match')
        return v
    
    @validator('phone')
    def validate_phone(cls, v):
        if v is None:
            return v
        phone_regex = r'^\+?1?\d{9,15}$'
        if not re.match(phone_regex, v):
            raise ValueError('Invalid phone number format')
        return v
    
    @validator('website')
    def validate_website(cls, v):
        if v is None:
            return v
        if not v.startswith(('http://', 'https://')):
            raise ValueError('Website must start with http:// or https://')
        return v
    
    @validator('tags')
    def validate_tags(cls, v):
        if len(v) > 10:
            raise ValueError('Maximum 10 tags allowed')
        for tag in v:
            if len(tag) > 20:
                raise ValueError(f'Tag "{tag}" is too long (max 20 characters)')
        return v

class Order(BaseModel):
    user_id: str
    items: List[Dict[str, Any]]
    total_amount: float = Field(..., gt=0)
    shipping_address: Dict[str, Any]
    billing_address: Dict[str, Any]
    payment_method: str
    order_date: datetime
    delivery_date: Optional[datetime] = None
    
    @validator('items')
    def validate_items(cls, v):
        if not v:
            raise ValueError('Order must contain at least one item')
        for item in v:
            if 'product_id' not in item:
                raise ValueError('Each item must have a product_id')
            if 'quantity' not in item or item['quantity'] <= 0:
                raise ValueError('Each item must have a positive quantity')
        return v
    
    @validator('delivery_date')
    def validate_delivery_date(cls, v, values):
        if v is not None:
            order_date = values.get('order_date')
            if order_date and v <= order_date:
                raise ValueError('Delivery date must be after order date')
        return v

class Product(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    price: float = Field(..., gt=0)
    category: str
    sku: str = Field(..., regex=r'^[A-Z]{2}-\d{6}$')
    description: Optional[str] = None
    specifications: Dict[str, Any] = {}
    in_stock: bool = True
    tags: List[str] = []
    
    @validator('category')
    def validate_category(cls, v):
        allowed_categories = ['electronics', 'clothing', 'books', 'home', 'sports']
        if v.lower() not in allowed_categories:
            raise ValueError(f'Category must be one of: {", ".join(allowed_categories)}')
        return v.lower()
    
    @validator('price')
    def validate_price(cls, v):
        if v > 10000:
            raise ValueError('Price cannot exceed $10,000')
        if v < 0.01:
            raise ValueError('Price must be at least $0.01')
        return round(v, 2)

# Advanced Validation Engine
class ValidationEngine:
    def __init__(self):
        self.rules = {}
        self.custom_validators = {}
        self.validation_history = []
        self.next_rule_id = 1
    
    def add_validation_rule(self, name: str, description: str, validation_type: ValidationType,
                          field_path: str, rule_definition: Dict[str, Any],
                          error_message: str, severity: ValidationSeverity = ValidationSeverity.ERROR) -> str:
        """Add a validation rule"""
        rule_id = f"rule_{self.next_rule_id:06d}"
        self.next_rule_id += 1
        
        rule = ValidationRule(
            id=rule_id,
            name=name,
            description=description,
            validation_type=validation_type,
            field_path=field_path,
            rule_definition=rule_definition,
            error_message=error_message,
            severity=severity
        )
        
        self.rules[rule_id] = rule
        return rule_id
    
    def validate_data(self, data: Dict[str, Any], schema: BaseModel = None) -> ValidationResult:
        """Validate data against all applicable rules"""
        result = ValidationResult(
            is_valid=True,
            field_path="root",
            value=data
        )
        
        # Validate against schema if provided
        if schema:
            try:
                schema_instance = schema(**data)
                # Store validated instance
                result.value = schema_instance
            except Exception as e:
                result.is_valid = False
                result.errors.append({
                    "type": "schema_validation",
                    "message": str(e),
                    "field": "schema"
                })
        
        # Apply custom rules
        for rule in self.rules.values():
            if not rule.enabled:
                continue
            
            rule_result = self._apply_rule(rule, data)
            if not rule_result.is_valid:
                result.is_valid = False
                result.errors.extend(rule_result.errors)
                result.warnings.extend(rule_result.warnings)
        
        # Record validation
        self.validation_history.append({
            "timestamp": datetime.now(),
            "data_hash": hash(str(data)),
            "result": result.dict()
        })
        
        return result
    
    def _apply_rule(self, rule: ValidationRule, data: Dict[str, Any]) -> ValidationResult:
        """Apply a single validation rule"""
        field_value = self._get_field_value(data, rule.field_path)
        
        result = ValidationResult(
            is_valid=True,
            field_path=rule.field_path,
            value=field_value,
            rule_name=rule.name
        )
        
        if rule.validation_type == ValidationType.FIELD_LEVEL:
            result = self._apply_field_level_rule(rule, field_value)
        elif rule.validation_type == ValidationType.CROSS_FIELD:
            result = self._apply_cross_field_rule(rule, data)
        elif rule.validation_type == ValidationType.BUSINESS_RULE:
            result = self._apply_business_rule(rule, data)
        elif rule.validation_type == ValidationType.CONDITIONAL:
            result = self._apply_conditional_rule(rule, data)
        
        return result
    
    def _get_field_value(self, data: Dict[str, Any], field_path: str) -> Any:
        """Get field value from data using dot notation"""
        keys = field_path.split('.')
        current = data
        
        for key in keys:
            if isinstance(current, dict) and key in current:
                current = current[key]
            elif isinstance(current, list) and key.isdigit():
                index = int(key)
                if 0 <= index < len(current):
                    current = current[index]
            else:
                return None
        
        return current
    
    def _apply_field_level_rule(self, rule: ValidationRule, value: Any) -> ValidationResult:
        """Apply field-level validation rule"""
        result = ValidationResult(
            is_valid=True,
            field_path=rule.field_path,
            value=value,
            rule_name=rule.name
        )
        
        rule_def = rule.rule_definition
        
        if rule_def.get("type") == "regex":
            pattern = rule_def.get("pattern")
            if pattern and not re.match(pattern, str(value)):
                result.is_valid = False
                result.errors.append({
                    "type": "regex_validation",
                    "message": rule.error_message,
                    "pattern": pattern
                })
        
        elif rule_def.get("type") == "range":
            min_val = rule_def.get("min")
            max_val = rule_def.get("max")
            if min_val is not None and value < min_val:
                result.is_valid = False
                result.errors.append({
                    "type": "range_validation",
                    "message": f"Value must be at least {min_val}"
                })
            if max_val is not None and value > max_val:
                result.is_valid = False
                result.errors.append({
                    "type": "range_validation",
                    "message": f"Value must be at most {max_val}"
                })
        
        elif rule_def.get("type") == "length":
            min_len = rule_def.get("min_length")
            max_len = rule_def.get("max_length")
            if isinstance(value, (str, list)):
                value_len = len(value)
                if min_len is not None and value_len < min_len:
                    result.is_valid = False
                    result.errors.append({
                        "type": "length_validation",
                        "message": f"Length must be at least {min_len}"
                    })
                if max_len is not None and value_len > max_len:
                    result.is_valid = False
                    result.errors.append({
                        "type": "length_validation",
                        "message": f"Length must be at most {max_len}"
                    })
        
        return result
    
    def _apply_cross_field_rule(self, rule: ValidationRule, data: Dict[str, Any]) -> ValidationResult:
        """Apply cross-field validation rule"""
        result = ValidationResult(
            is_valid=True,
            field_path=rule.field_path,
            value=data,
            rule_name=rule.name
        )
        
        rule_def = rule.rule_definition
        
        if rule_def.get("type") == "field_comparison":
            field1 = rule_def.get("field1")
            field2 = rule_def.get("field2")
            operator = rule_def.get("operator")
            
            value1 = self._get_field_value(data, field1)
            value2 = self._get_field_value(data, field2)
            
            if operator == "equals" and value1 != value2:
                result.is_valid = False
                result.errors.append({
                    "type": "field_comparison",
                    "message": rule.error_message,
                    "field1": field1,
                    "field2": field2
                })
            elif operator == "greater_than" and not (value1 > value2):
                result.is_valid = False
                result.errors.append({
                    "type": "field_comparison",
                    "message": rule.error_message,
                    "field1": field1,
                    "field2": field2
                })
        
        elif rule_def.get("type") == "conditional_dependency":
            condition_field = rule_def.get("condition_field")
            condition_value = rule_def.get("condition_value")
            target_field = rule_def.get("target_field")
            
            actual_condition_value = self._get_field_value(data, condition_field)
            target_value = self._get_field_value(data, target_field)
            
            if actual_condition_value == condition_value and not target_value:
                result.is_valid = False
                result.errors.append({
                    "type": "conditional_dependency",
                    "message": rule.error_message,
                    "condition_field": condition_field,
                    "target_field": target_field
                })
        
        return result
    
    def _apply_business_rule(self, rule: ValidationRule, data: Dict[str, Any]) -> ValidationResult:
        """Apply business rule validation"""
        result = ValidationResult(
            is_valid=True,
            field_path=rule.field_path,
            value=data,
            rule_name=rule.name
        )
        
        rule_def = rule.rule_definition
        
        if rule_def.get("type") == "business_logic":
            # Example: Business hours validation
            if rule_def.get("business_hours"):
                current_hour = datetime.now().hour
                if current_hour < 9 or current_hour > 17:
                    result.is_valid = False
                    result.errors.append({
                        "type": "business_hours",
                        "message": "Operation only allowed during business hours (9 AM - 5 PM)"
                    })
            
            # Example: Inventory validation
            if rule_def.get("inventory_check"):
                product_id = self._get_field_value(data, "product_id")
                quantity = self._get_field_value(data, "quantity")
                
                # Simulated inventory check
                inventory = self._get_inventory(product_id)
                if quantity > inventory:
                    result.is_valid = False
                    result.errors.append({
                        "type": "inventory",
                        "message": f"Insufficient inventory. Available: {inventory}"
                    })
        
        return result
    
    def _apply_conditional_rule(self, rule: ValidationRule, data: Dict[str, Any]) -> ValidationResult:
        """Apply conditional validation rule"""
        result = ValidationResult(
            is_valid=True,
            field_path=rule.field_path,
            value=data,
            rule_name=rule.name
        )
        
        rule_def = rule.rule_definition
        
        if rule_def.get("type") == "conditional":
            condition = rule_def.get("condition")
            then_rules = rule_def.get("then_rules", [])
            else_rules = rule_def.get("else_rules", [])
            
            condition_met = self._evaluate_condition(condition, data)
            
            rules_to_apply = then_rules if condition_met else else_rules
            
            for sub_rule in rules_to_apply:
                sub_result = self._apply_sub_rule(sub_rule, data)
                if not sub_result.is_valid:
                    result.is_valid = False
                    result.errors.extend(sub_result.errors)
        
        return result
    
    def _evaluate_condition(self, condition: Dict[str, Any], data: Dict[str, Any]) -> bool:
        """Evaluate a condition expression"""
        field = condition.get("field")
        operator = condition.get("operator")
        value = condition.get("value")
        
        actual_value = self._get_field_value(data, field)
        
        if operator == "equals":
            return actual_value == value
        elif operator == "not_equals":
            return actual_value != value
        elif operator == "greater_than":
            return actual_value > value
        elif operator == "less_than":
            return actual_value < value
        elif operator == "in":
            return actual_value in value
        elif operator == "not_in":
            return actual_value not in value
        
        return False
    
    def _apply_sub_rule(self, sub_rule: Dict[str, Any], data: Dict[str, Any]) -> ValidationResult:
        """Apply a sub-rule within conditional validation"""
        field_path = sub_rule.get("field")
        rule_def = sub_rule.get("rule")
        
        field_value = self._get_field_value(data, field_path)
        
        temp_rule = ValidationRule(
            id="temp",
            name="temp",
            description="temp",
            validation_type=ValidationType.FIELD_LEVEL,
            field_path=field_path,
            rule_definition=rule_def,
            error_message=sub_rule.get("error_message", "Validation failed"),
            severity=ValidationSeverity.ERROR
        )
        
        return self._apply_field_level_rule(temp_rule, field_value)
    
    def _get_inventory(self, product_id: str) -> int:
        """Simulated inventory lookup"""
        # Simulated inventory data
        inventory_data = {
            "PROD001": 100,
            "PROD002": 50,
            "PROD003": 200,
            "PROD004": 0
        }
        return inventory_data.get(product_id, 0)
    
    def get_validation_statistics(self) -> Dict[str, Any]:
        """Get validation statistics"""
        if not self.validation_history:
            return {"total_validations": 0}
        
        total_validations = len(self.validation_history)
        failed_validations = len([v for v in self.validation_history if not v["result"]["is_valid"]])
        
        return {
            "total_validations": total_validations,
            "failed_validations": failed_validations,
            "success_rate": ((total_validations - failed_validations) / total_validations * 100) if total_validations > 0 else 0,
            "active_rules": len([r for r in self.rules.values() if r.enabled]),
            "total_rules": len(self.rules)
        }

# Initialize validation engine
validation_engine = ValidationEngine()

# Add custom validation rules
validation_engine.add_validation_rule(
    "Username Format",
    "Ensures username follows proper format",
    ValidationType.FIELD_LEVEL,
    "username",
    {"type": "regex", "pattern": "^[a-zA-Z0-9_]{3,20}$"},
    "Username must be 3-20 characters, alphanumeric and underscores only"
)

validation_engine.add_validation_rule(
    "Password Strength",
    "Ensures password meets strength requirements",
    ValidationType.FIELD_LEVEL,
    "password",
    {"type": "regex", "pattern": "^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$"},
    "Password must contain at least one lowercase, one uppercase, one digit, and one special character"
)

validation_engine.add_validation_rule(
    "Email Domain",
    "Ensures email is from allowed domain",
    ValidationType.FIELD_LEVEL,
    "email",
    {"type": "regex", "pattern": "^[a-zA-Z0-9._%+-]+@(example\.com|test\.org)$"},
    "Email must be from example.com or test.org domain"
)

validation_engine.add_validation_rule(
    "Password Confirmation",
    "Ensures password fields match",
    ValidationType.CROSS_FIELD,
    "password",
    {"type": "field_comparison", "field1": "password", "field2": "confirm_password", "operator": "equals"},
    "Passwords must match"
)

validation_engine.add_validation_rule(
    "Adult User",
    "Ensures user is 18 or older",
    ValidationType.BUSINESS_RULE,
    "age",
    {"type": "business_logic", "min_age": 18},
    "User must be 18 years or older"
)

# API Endpoints
@app.post("/validate/user")
async def validate_user(user_data: dict):
    """Validate user data with advanced rules"""
    result = validation_engine.validate_data(user_data, User)
    return result.dict()

@app.post("/validate/order")
async def validate_order(order_data: dict):
    """Validate order data with advanced rules"""
    result = validation_engine.validate_data(order_data, Order)
    return result.dict()

@app.post("/validate/product")
async def validate_product(product_data: dict):
    """Validate product data with advanced rules"""
    result = validation_engine.validate_data(product_data, Product)
    return result.dict()

@app.post("/validate/custom")
async def validate_custom(data: dict, rules: List[dict]):
    """Validate data with custom rules"""
    # Add temporary custom rules
    temp_rule_ids = []
    for rule_data in rules:
        rule_id = validation_engine.add_validation_rule(
            rule_data["name"],
            rule_data["description"],
            ValidationType(rule_data["validation_type"]),
            rule_data["field_path"],
            rule_data["rule_definition"],
            rule_data["error_message"],
            ValidationSeverity(rule_data.get("severity", "error"))
        )
        temp_rule_ids.append(rule_id)
    
    result = validation_engine.validate_data(data)
    
    # Clean up temporary rules
    for rule_id in temp_rule_ids:
        del validation_engine.rules[rule_id]
    
    return result.dict()

@app.get("/validation/rules")
async def list_validation_rules():
    """List all validation rules"""
    return {"rules": [rule.dict() for rule in validation_engine.rules.values()]}

@app.post("/validation/rules")
async def add_validation_rule(name: str, description: str, validation_type: ValidationType,
                          field_path: str, rule_definition: dict,
                          error_message: str, severity: ValidationSeverity = ValidationSeverity.ERROR):
    """Add a new validation rule"""
    rule_id = validation_engine.add_validation_rule(
        name, description, validation_type, field_path, rule_definition, error_message, severity
    )
    return {"rule_id": rule_id, "message": "Validation rule added successfully"}

@app.get("/validation/statistics")
async def get_validation_statistics():
    """Get validation statistics"""
    return validation_engine.get_validation_statistics()

# Demo endpoints
@app.post("/demo/validation-showcase")
async def validation_showcase():
    """Demonstrate various validation scenarios"""
    
    test_cases = [
        {
            "name": "Valid User",
            "data": {
                "username": "john_doe",
                "email": "john@example.com",
                "age": 25,
                "password": "SecurePass123!",
                "confirm_password": "SecurePass123!",
                "phone": "+1234567890",
                "website": "https://example.com",
                "tags": ["developer", "python"]
            }
        },
        {
            "name": "Invalid Email",
            "data": {
                "username": "jane_doe",
                "email": "invalid-email",
                "age": 25,
                "password": "Password123!",
                "confirm_password": "Password123!"
            }
        },
        {
            "name": "Weak Password",
            "data": {
                "username": "bob_smith",
                "email": "bob@example.com",
                "age": 30,
                "password": "weak",
                "confirm_password": "weak"
            }
        },
        {
            "name": "Underage User",
            "data": {
                "username": "teen_user",
                "email": "teen@example.com",
                "age": 16,
                "password": "TeenPass123!",
                "confirm_password": "TeenPass123!"
            }
        }
    ]
    
    results = []
    for test_case in test_cases:
        result = validation_engine.validate_data(test_case["data"], User)
        results.append({
            "test_name": test_case["name"],
            "data": test_case["data"],
            "validation_result": result.dict()
        })
    
    return {
        "message": "Validation showcase completed",
        "test_cases": results,
        "statistics": validation_engine.get_validation_statistics()
    }

@app.post("/demo/complex-validation")
async def complex_validation_demo():
    """Demonstrate complex validation scenarios"""
    
    # Complex order validation
    complex_order = {
        "user_id": "user_123",
        "items": [
            {"product_id": "PROD001", "quantity": 2},
            {"product_id": "PROD002", "quantity": 1}
        ],
        "total_amount": 299.99,
        "shipping_address": {
            "street": "123 Main St",
            "city": "New York",
            "state": "NY",
            "zip": "10001"
        },
        "billing_address": {
            "street": "123 Main St",
            "city": "New York",
            "state": "NY",
            "zip": "10001"
        },
        "payment_method": "credit_card",
        "order_date": datetime.now(),
        "delivery_date": datetime.now()
    }
    
    # Add complex validation rule
    validation_engine.add_validation_rule(
        "Billing Address Match",
        "Ensures billing address matches shipping address",
        ValidationType.CROSS_FIELD,
        "billing_address",
        {"type": "field_comparison", "field1": "shipping_address", "field2": "billing_address", "operator": "equals"},
        "Billing address must match shipping address"
    )
    
    # Add inventory validation rule
    validation_engine.add_validation_rule(
        "Stock Availability",
        "Ensures products are in stock",
        ValidationType.BUSINESS_RULE,
        "items",
        {"type": "inventory_check"},
        "One or more products are out of stock"
    )
    
    result = validation_engine.validate_data(complex_order, Order)
    
    return {
        "message": "Complex validation demo completed",
        "order_data": complex_order,
        "validation_result": result.dict()
    }

@app.post("/demo/conditional-validation")
async def conditional_validation_demo():
    """Demonstrate conditional validation"""
    
    # Test conditional validation scenarios
    scenarios = [
        {
            "name": "Premium User with Credit Card",
            "data": {
                "user_type": "premium",
                "payment_method": "credit_card",
                "credit_card_number": "4111111111111111"
            }
        },
        {
            "name": "Basic User with PayPal",
            "data": {
                "user_type": "basic",
                "payment_method": "paypal",
                "paypal_email": "user@example.com"
            }
        },
        {
            "name": "Invalid Payment Method",
            "data": {
                "user_type": "basic",
                "payment_method": "credit_card"  # Basic users can't use credit card
            }
        }
    ]
    
    # Add conditional validation rule
    validation_engine.add_validation_rule(
        "Payment Method Validation",
        "Validates payment method based on user type",
        ValidationType.CONDITIONAL,
        "payment_method",
        {
            "type": "conditional",
            "condition": {
                "field": "user_type",
                "operator": "equals",
                "value": "premium"
            },
            "then_rules": [
                {
                    "field": "payment_method",
                    "rule": {"type": "in", "value": ["credit_card", "paypal", "bank_transfer"]},
                    "error_message": "Invalid payment method for premium user"
                }
            ],
            "else_rules": [
                {
                    "field": "payment_method",
                    "rule": {"type": "in", "value": ["paypal", "bank_transfer"]},
                    "error_message": "Basic users can only use PayPal or bank transfer"
                }
            ]
        }
    )
    
    results = []
    for scenario in scenarios:
        result = validation_engine.validate_data(scenario["data"])
        results.append({
            "scenario_name": scenario["name"],
            "data": scenario["data"],
            "validation_result": result.dict()
        })
    
    return {
        "message": "Conditional validation demo completed",
        "scenarios": results,
        "statistics": validation_engine.get_validation_statistics()
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API Data Validation",
        "validation_types": [t.value for t in ValidationType],
        "validation_severities": [s.value for s in ValidationSeverity],
        "endpoints": {
            "validation": {
                "validate_user": "POST /validate/user",
                "validate_order": "POST /validate/order",
                "validate_product": "POST /validate/product",
                "validate_custom": "POST /validate/custom"
            },
            "rules": {
                "list": "GET /validation/rules",
                "add": "POST /validation/rules"
            },
            "statistics": "GET /validation/statistics"
            }
        },
        "demo": {
            "validation_showcase": "/demo/validation-showcase",
            "complex_validation": "/demo/complex-validation",
            "conditional_validation": "/demo/conditional-validation"
        },
        "features": [
            "Field-level validation",
            "Cross-field validation",
            "Business rule validation",
            "Conditional validation",
            "Custom validation rules",
            "Real-time validation",
            "Error message customization",
            "Validation statistics"
        ],
        "validation_concepts": {
            "field_level": "Validate individual fields independently",
            "cross_field": "Validate relationships between fields",
            "business_rules": "Apply business logic validation",
            "conditional": "Apply rules based on conditions",
            "custom_rules": "Define custom validation logic"
        },
        "pydantic_features": {
            "validators": "Custom field validators",
            "field_validation": "Built-in field validation",
            "model_validation": "Complete model validation",
            "error_handling": "Structured error responses"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
