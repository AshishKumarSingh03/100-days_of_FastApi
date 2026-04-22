# Example: Pydantic Validation Patterns
from pydantic import BaseModel, Field, EmailStr, field_validator, model_validator
from typing import Annotated


class UserCreate(BaseModel):
    """User registration with validation"""
    email: EmailStr
    password: str = Field(..., min_length=8)
    age: int = Field(..., ge=18)
    username: str = Field(..., min_length=3, max_length=20)
    
    @field_validator('username')
    @classmethod
    def username_alphanumeric(cls, v: str) -> str:
        if not v.isalnum():
            raise ValueError('Username must be alphanumeric')
        return v


class Address(BaseModel):
    """Nested address model"""
    street: str
    city: str
    zip_code: str = Field(..., pattern=r'^\d{5}$')  # US ZIP code


class ProductCreate(BaseModel):
    """Product with custom validation"""
    name: str
    price: float = Field(..., gt=0)
    discount_percentage: float = Field(0, ge=0, le=100)
    final_price: float
    
    @model_validator(mode='after')
    def check_price_calculation(self) -> 'ProductCreate':
        expected = self.price - (self.price * self.discount_percentage / 100)
        if abs(self.final_price - expected) > 0.01:
            raise ValueError(
                f'final_price should be {expected}, got {self.final_price}'
            )
        return self


if __name__ == "__main__":
    # Test valid user
    try:
        user = UserCreate(
            email="test@example.com",
            password="securepass123",
            age=25,
            username="john123"
        )
        print(f"✓ Valid user: {user}")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    # Test invalid username
    try:
        user = UserCreate(
            email="test@example.com",
            password="securepass123",
            age=25,
            username="john@123"  # Invalid: contains @
        )
        print(f"✓ Valid user: {user}")
    except Exception as e:
        print(f"✗ Validation error: {e}")
