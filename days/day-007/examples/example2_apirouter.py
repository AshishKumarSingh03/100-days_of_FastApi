# Example 2: Modular Structure with APIRouter
from fastapi import FastAPI, APIRouter

app = FastAPI()

# Users router
users_router = APIRouter(prefix="/users", tags=["users"])

@users_router.get("/")
async def get_users():
    return [{"id": 1, "name": "Alice"}, {"id": 2, "name": "Bob"}]

@users_router.get("/{user_id}")
async def get_user(user_id: int):
    return {"id": user_id, "name": f"User {user_id}"}

# Posts router
posts_router = APIRouter(prefix="/posts", tags=["posts"])

@posts_router.get("/")
async def get_posts():
    return [{"id": 1, "title": "Post 1"}, {"id": 2, "title": "Post 2"}]

# Include routers
app.include_router(users_router)
app.include_router(posts_router)
