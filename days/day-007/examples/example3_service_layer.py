# Example 3: Service Layer Pattern
from fastapi import FastAPI, Depends, APIRouter
from typing import List

app = FastAPI()

# Service layer - business logic
class UserService:
    def __init__(self):
        self.users_db = [
            {"id": 1, "name": "Alice", "email": "alice@example.com"},
            {"id": 2, "name": "Bob", "email": "bob@example.com"}
        ]
    
    async def get_all_users(self) -> List[dict]:
        """Get all users from database"""
        return self.users_db
    
    async def get_user_by_id(self, user_id: int) -> dict | None:
        """Get user by ID"""
        for user in self.users_db:
            if user["id"] == user_id:
                return user
        return None

# Dependency injection for service
def get_user_service():
    return UserService()

# Router layer - HTTP handling only
users_router = APIRouter(prefix="/users", tags=["users"])

@users_router.get("/")
async def get_users(service: UserService = Depends(get_user_service)):
    return await service.get_all_users()

@users_router.get("/{user_id}")
async def get_user(
    user_id: int, 
    service: UserService = Depends(get_user_service)
):
    user = await service.get_user_by_id(user_id)
    if not user:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="User not found")
    return user

app.include_router(users_router)
