# Example 4: POST Endpoint with Request Body & Pydantic Models
from fastapi import FastAPI
from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    """Pydantic model for user creation request body"""
    name: str
    email: EmailStr  # Built-in email validation
    age: int | None = None
    is_active: bool = True


class UserResponse(BaseModel):
    """Pydantic model for user response"""
    id: int
    name: str
    email: str
    age: int | None
    is_active: bool


app = FastAPI(title="Request Body Demo")

# Mock database
fake_db = []
next_id = 1


@app.post("/users/", response_model=UserResponse)
async def create_user(user: UserCreate):
    """
    Create a new user
    
    Request body:
    {
        "name": "Alice",
        "email": "alice@example.com",
        "age": 25,
        "is_active": true
    }
    
    Invalid requests will automatically return 422 error
    """
    global next_id
    
    # Create user object
    user_data = user.model_dump()
    user_data["id"] = next_id
    fake_db.append(user_data)
    next_id += 1
    
    return user_data


@app.get("/users/")
async def list_users():
    """List all users"""
    return {"users": fake_db, "count": len(fake_db)}


# Run with: uvicorn example4:app --reload
