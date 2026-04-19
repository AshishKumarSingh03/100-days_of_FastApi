# Day 003 - Request Body & Pydantic Validation

🎯 **Objective**
Master Pydantic v2 for advanced request body validation, including nested models, custom validators, and complex data structures.

📚 **Concepts Covered**
- Pydantic BaseModel and Field validation
- Built-in validators (email, URL, UUID)
- Custom validators with `@field_validator`
- Nested models and relationships
- Optional fields and defaults
- Model inheritance patterns
- Validation error handling

🧠 **Theory**

## Why Pydantic?

Pydantic solves a critical problem: **data validation at application boundaries**.

**The Problem:**
- API endpoints receive untrusted data
- Manual validation is error-prone and repetitive
- Type hints alone don't validate runtime data
- Business rules need enforcement

**Pydantic's Solution:**
- Declarative validation using type hints
- Automatic coercion (string "123" → int 123)
- Rich error messages
- JSON Schema generation
- IDE autocomplete support

## Field-Level vs Model-Level Validation

**Field Validators** (`@field_validator`):
- Validate individual fields
- Run before model instantiation
- Example: Validate email format, age range

**Model Validators** (`@model_validator`):
- Validate across multiple fields
- Have access to entire data
- Example: end_date > start_date

## Nested Models

Real-world data is hierarchical:

```python
class Address(BaseModel):
    street: str
    city: str
    zip_code: str

class User(BaseModel):
    name: str
    email: str
    address: Address  # Nested model
```

Pydantic validates the entire tree automatically.

## Validation Errors

Pydantic raises `ValidationError` with detailed information:
- Which field failed
- Why it failed
- What value was provided
- How to fix it

FastAPI automatically converts these to 422 responses.

🔍 **Real-World Context**

Pydantic validation is used in:
- **User Registration**: Email validation, password strength, username uniqueness
- **E-commerce**: Product pricing rules, inventory constraints, shipping validation
- **Financial Systems**: Transaction limits, currency validation, compliance checks
- **Content Management**: Rich text validation, media type checking, SEO metadata

Production considerations:
- Validate early (fail fast)
- Provide clear error messages
- Don't trust client data
- Use strict mode for critical operations
