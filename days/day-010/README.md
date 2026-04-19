# Day 010 - Mini Project: In-Memory CRUD API

🎯 **Objective**
Build a complete CRUD API using in-memory storage, applying all concepts from Days 1-9.

📚 **Concepts Covered**
- Complete FastAPI application structure
- In-memory data storage patterns
- Full CRUD operations
- Error handling best practices
- Input validation with Pydantic
- Async/await patterns
- API documentation

🧠 **Theory**

## In-Memory Storage Pattern

Before adding database complexity, master CRUD with simple data structures:

```python
# Fake database
fake_users_db = [
    {"id": 1, "name": "Alice", "email": "alice@example.com"},
    {"id": 2, "name": "Bob", "email": "bob@example.com"}
]

next_id = 3
```

Benefits for learning:
- No database setup required
- Focus on API design
- Instant feedback
- Easy to debug

## Complete CRUD Operations

**CREATE:**
```python
@app.post("/users/", response_model=UserResponse, status_code=201)
async def create_user(user: UserCreate):
    global next_id
    new_user = {"id": next_id, **user.model_dump()}
    fake_users_db.append(new_user)
    next_id += 1
    return new_user
```

**READ (Single):**
```python
@app.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: int):
    for user in fake_users_db:
        if user["id"] == user_id:
            return user
    raise HTTPException(status_code=404, detail="User not found")
```

**READ (List with Pagination):**
```python
@app.get("/users/", response_model=List[UserResponse])
async def get_users(skip: int = 0, limit: int = 10):
    return fake_users_db[skip : skip + limit]
```

**UPDATE:**
```python
@app.patch("/users/{user_id}", response_model=UserResponse)
async def update_user(user_id: int, user_update: UserUpdate):
    for i, user in enumerate(fake_users_db):
        if user["id"] == user_id:
            update_data = user_update.model_dump(exclude_unset=True)
            fake_users_db[i].update(update_data)
            return fake_users_db[i]
    raise HTTPException(404, "User not found")
```

**DELETE:**
```python
@app.delete("/users/{user_id}", status_code=204)
async def delete_user(user_id: int):
    for i, user in enumerate(fake_users_db):
        if user["id"] == user_id:
            del fake_users_db[i]
            return None
    raise HTTPException(404, "User not found")
```

## Project Structure

Apply modularization from Day 7:

```
day-010-project/
├── main.py
├── routers/
│   ├── users.py
│   └── posts.py
├── schemas/
│   ├── user.py
│   └── post.py
├── services/
│   ├── user_service.py
│   └── post_service.py
└── utils/
    └── exceptions.py
```

🔍 **Real-World Context**

In-memory storage is used for:
- **Prototyping**: Quick MVP development
- **Testing**: Unit tests without database
- **Caching**: Temporary data storage
- **Configuration**: Runtime settings
- **Session Management**: Short-term user sessions
