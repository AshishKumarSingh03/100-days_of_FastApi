# Example 2: Path Parameters with Type Validation
from fastapi import FastAPI

app = FastAPI(title="Path Parameters Demo")


@app.get("/users/{user_id}")
async def get_user(user_id: int):
    """
    Get user by ID - user_id is automatically validated as integer
    
    Try accessing:
    - /users/123 → Works fine
    - /users/abc → Returns 422 validation error
    """
    return {
        "id": user_id,
        "name": f"User {user_id}",
        "email": f"user{user_id}@example.com"
    }


@app.get("/items/{item_id}/details")
async def get_item_details(item_id: int):
    """Path parameter in the middle of the path"""
    return {
        "item_id": item_id,
        "details": f"Details for item {item_id}",
        "in_stock": True
    }


# Run with: uvicorn example2:app --reload
