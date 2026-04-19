# Day 011 - Pydantic Schemas & ORM Integration

🎯 **Objective**
Master the separation of database models and API schemas using Pydantic for data validation and serialization.

📚 **Concepts Covered**
- Pydantic BaseModel vs SQLAlchemy Model
- Schema inheritance patterns
- `from_attributes` (formerly orm_mode)
- Nested schemas for relationships
- Read vs Write schemas
- Computed properties in schemas

🧠 **Theory**

## Why Separate Models and Schemas?

**Database Model:**
```python
class User(Base):
    id = Column(Integer, primary_key=True)
    password_hash = Column(String)  # Never expose!
    email = Column(String)
```

**API Schema:**
```python
class UserResponse(BaseModel):
    id: int
    email: str
    name: str
    # No password_hash!
```

Separation ensures:
- Security (hide sensitive fields)
- Flexibility (different views for different endpoints)
- Validation (Pydantic validates incoming data)

## from_attributes Pattern

```python
class UserSchema(BaseModel):
    id: int
    email: str
    
    class Config:
        from_attributes = True

# Convert ORM to schema
user_schema = UserSchema.model_validate(orm_user)
```

Automatically reads attributes from SQLAlchemy model.

## Schema Inheritance

```python
class UserBase(BaseModel):
    email: str
    name: str

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    email: Optional[str] = None
    name: Optional[str] = None

class UserResponse(UserBase):
    id: int
    created_at: datetime
```

DRY principle for schemas.

## Nested Schemas

```python
class PostSchema(BaseModel):
    id: int
    title: str
    author: UserSchema
    
class UserSchema(BaseModel):
    id: int
    posts: List[PostSchema] = []
```

Represents relationships in API responses.

🔍 **Real-World Context**

Schema patterns in production:
- **Public vs Admin schemas**: Different fields for different user roles
- **Versioning**: v1/v2 schemas for API evolution
- **Partial updates**: PATCH requests with optional fields
- **Serialization performance**: Avoid N+1 queries with proper loading
