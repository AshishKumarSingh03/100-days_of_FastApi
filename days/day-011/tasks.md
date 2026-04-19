# Day 011 - Tasks

## Task 1: Create Base Schemas

Define Pydantic schemas:

1. Create `schemas/user.py`
2. Define UserBase, UserCreate, UserUpdate, UserResponse
3. Add proper types and validation
4. Test schema validation with sample data

---

## Task 2: Enable from_attributes

Configure ORM integration:

1. Add `model_config = ConfigDict(from_attributes=True)` to schemas
2. Create endpoint that returns ORM object
3. FastAPI auto-converts to Pydantic schema
4. Test response format

---

## Task 3: Nested Schemas

Handle relationships:

1. Create PostSchema with nested Author (UserSchema)
2. Add posts relationship to UserSchema
3. Create endpoints returning nested data
4. Verify JSON structure

---

## Task 4: Read vs Write Schemas

Different schemas for different operations:

1. UserCreate: requires password
2. UserUpdate: all fields optional
3. UserResponse: includes id, timestamps, no password
4. Use correct schema in each endpoint

---

## Task 5: Computed Properties

Add derived fields:

1. Add `@property` to SQLAlchemy model
2. Include in schema
3. Pydantic automatically picks it up
4. Example: `full_name`, `age`, `post_count`

---

## 🧪 Assignment

Build **Complete CRUD with Schemas**:

**Requirements:**
- Separate schemas for Create, Update, Response
- Nested schemas for relationships
- Password never in response
- Proper validation on input
- Type hints throughout

**Endpoints:**
- POST /users/ (UserCreate → UserResponse)
- GET /users/{id} (UserResponse)
- PATCH /users/{id} (UserUpdate → UserResponse)

---

## 🚀 Advanced Challenge

1. **Generic Response Wrapper**: `{data, meta, pagination}`
2. **Schema Validation**: Custom validators for complex rules
3. **Discriminated Unions**: Different schemas based on type field

**Next Day:** CRUD Operations with Database
