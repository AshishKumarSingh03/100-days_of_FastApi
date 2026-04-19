# Day 010 - Tasks

## 🎯 Mini Project: Task Management API

Build a complete **Task Management System** with in-memory storage.

---

## Task 1: Project Setup

Set up the project structure:

1. Create directory structure:
   ```
   day-010-project/
   ├── main.py
   ├── routers/
   │   ├── tasks.py
   │   └── users.py
   ├── schemas/
   │   ├── task.py
   │   └── user.py
   └── services/
       ├── task_service.py
       └── user_service.py
   ```

2. Install dependencies
3. Create basic FastAPI app
4. Set up in-memory storage

---

## Task 2: User CRUD Operations

Implement user management:

**Schemas needed:**
- `UserBase`: email, name
- `UserCreate`: extends UserBase
- `UserUpdate`: all fields optional
- `UserResponse`: includes id

**Endpoints:**
- POST `/users/` - Create user
- GET `/users/` - List users (with pagination)
- GET `/users/{user_id}` - Get user
- PATCH `/users/{user_id}` - Update user
- DELETE `/users/{user_id}` - Delete user

---

## Task 3: Task CRUD Operations

Implement task management:

**Schemas needed:**
- `TaskBase`: title, description, status (pending/completed), priority (low/medium/high)
- `TaskCreate`: extends TaskBase + owner_id
- `TaskUpdate`: all fields optional
- `TaskResponse`: includes id, created_at

**Endpoints:**
- POST `/tasks/` - Create task
- GET `/tasks/` - List tasks (filter by status, priority)
- GET `/tasks/{task_id}` - Get task
- PATCH `/tasks/{task_id}` - Update task
- DELETE `/tasks/{task_id}` - Delete task

---

## Task 4: Advanced Features

Add complexity:

1. **Task Assignment**: Link tasks to users
2. **Filtering**: Filter tasks by status, priority, user
3. **Sorting**: Sort by priority, created_at
4. **Pagination**: Paginate task lists
5. **Validation**: Ensure valid status transitions

```python
# Example filtering
@app.get("/tasks/")
async def get_tasks(
    skip: int = 0,
    limit: int = 10,
    status: str | None = None,
    priority: str | None = None,
    owner_id: int | None = None
):
    # Implement filtering logic
    pass
```

---

## Task 5: Error Handling & Documentation

Polish the API:

1. Add proper error responses
2. Handle edge cases (not found, conflicts)
3. Document with examples in Swagger UI
4. Add response models
5. Test all endpoints via /docs

---

## 🧪 Final Requirements

**Your API should have:**
- ✅ Complete CRUD for Users and Tasks
- ✅ In-memory data storage
- ✅ Input validation with Pydantic
- ✅ Proper error handling
- ✅ Pagination and filtering
- ✅ Modular structure (routers, schemas, services)
- ✅ Async/await patterns
- ✅ Interactive documentation

**Test it thoroughly:**
- Create users
- Create tasks assigned to users
- Filter and paginate results
- Update task status
- Delete resources

---

## 🚀 Advanced Challenges

1. **Search**: Add full-text search for tasks
2. **Bulk Operations**: Create multiple tasks at once
3. **Audit Trail**: Track task history
4. **Due Dates**: Add deadline tracking
5. **Statistics**: Endpoint showing task completion stats

**Example Challenge:**
```python
@app.get("/stats/user/{user_id}")
async def get_user_stats(user_id: int):
    # Return: total tasks, completed, pending, completion rate
    pass
```

---

## Submission Checklist

- [ ] All CRUD operations working
- [ ] Filtering and pagination implemented
- [ ] Proper error handling
- [ ] Modular code structure
- [ ] Tested via Swagger UI
- [ ] Code is clean and documented

**Next Day:** SQLAlchemy 2.0 Setup & ORM Basics
