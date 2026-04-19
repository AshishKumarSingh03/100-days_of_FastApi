# Example 1: Basic Monolithic Structure
from fastapi import FastAPI

app = FastAPI()

# All routes in single file - hard to maintain
@app.get("/users")
async def get_users():
    return [{"id": 1, "name": "Alice"}]

@app.get("/posts")
async def get_posts():
    return [{"id": 1, "title": "Post 1"}]
