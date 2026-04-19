# Day 004 - Response Models & Serialization

🎯 **Objective**
Learn to control API output using Pydantic response models, serialization strategies, and data transformation patterns.

📚 **Concepts Covered**
- `response_model` parameter
- Response model inheritance
- Field exclusion with `exclude`
- Computed fields with `@computed_field`
- Nested response serialization
- Handling None values
- Custom JSON encoding

🧠 **Theory**

## Why Separate Request & Response Models?

**Security:**
- Never expose internal fields (passwords, tokens)
- Hide implementation details from clients
- Prevent information leakage

**Flexibility:**
- Different shapes for different endpoints
- Add computed fields not in database
- Format data differently than input

**Example:**
```python
class UserCreate(BaseModel):
    email: str
    password: str  # Input only

class UserResponse(BaseModel):
    id: int
    email: str
    created_at: datetime  # Added by system
    # password never exposed
```

## Serialization Strategies

**Include/Exclude:**
```python
# Exclude sensitive fields
return user.model_dump(exclude={'password'})

# Include only needed fields
return user.model_dump(include={'id', 'email'})
```

**Computed Fields (Pydantic v2):**
```python
class ProductResponse(BaseModel):
    price: float
    discount: float
    
    @computed_field
    def final_price(self) -> float:
        return self.price - self.discount
```

## Response Model vs Return Type

FastAPI allows returning dict/ORM objects even when response_model is specified:

```python
@app.get("/users/", response_model=UserResponse)
async def get_users():
    return {"id": 1, "email": "test@example.com"}  # Dict auto-converted
```

The response_model validates and serializes the output.

🔍 **Real-World Context**

Response models are critical in:
- **Public APIs**: Control exactly what external consumers see
- **Multi-tenant Systems**: Different fields for different user roles
- **Legacy Integration**: Transform modern data to legacy-compatible formats
- **Performance**: Reduce payload size by excluding unnecessary fields

Best practices:
- Always use response_model (explicit contract)
- Create separate models for list vs detail views
- Use computed fields for derived data
- Never rely on automatic dict serialization
