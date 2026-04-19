# Day 000 - Tasks

## Task 1: Environment Setup

Set up your development environment:

1. **Create Virtual Environment**
   ```bash
   python -m venv fastapi_env
   source fastapi_env/bin/activate  # Linux/Mac
   # or
   fastapi_env\Scripts\activate     # Windows
   ```

2. **Install Required Packages**
   ```bash
   pip install fastapi uvicorn httpie black pytest
   ```

3. **Verify Installation**
   ```bash
   python -c "import fastapi; print('FastAPI:', fastapi.__version__)"
   python -c "import uvicorn; print('Uvicorn:', uvicorn.__version__)"
   ```

**Expected Output:**
- FastAPI and Uvicorn versions should print without errors
- All packages should install successfully

---

## Task 2: Create Your First FastAPI App

Create a basic FastAPI application:

1. Create `main.py` with:
   - Root endpoint returning "Hello World"
   - Health check endpoint at `/health`
   - Info endpoint at `/info` with app details

2. **Requirements:**
   - Use async functions
   - Return JSON responses
   - Include proper type hints

**Expected Endpoints:**
- `GET /` -> `{"message": "Hello World"}`
- `GET /health` -> `{"status": "healthy"}`
- `GET /info` -> `{"app": "FastAPI", "version": "0.1.0"}`

---

## Task 3: Run and Test Your App

Start your application and test it:

1. **Start the Server**
   ```bash
   uvicorn main:app --reload --port 8000
   ```

2. **Test with HTTPie**
   ```bash
   http GET http://localhost:8000/
   http GET http://localhost:8000/health
   http GET http://localhost:8000/info
   ```

3. **Test with curl**
   ```bash
   curl http://localhost:8000/
   curl http://localhost:8000/health
   curl http://localhost:8000/info
   ```

**Expected Results:**
- Server should start without errors
- All endpoints should return correct JSON responses
- Browser should show API docs at `http://localhost:8000/docs`

---

## Task 4: Explore Auto-Generated Documentation

Explore FastAPI's automatic documentation:

1. **Swagger UI**
   - Visit `http://localhost:8000/docs`
   - Try out each endpoint
   - Check request/response schemas

2. **ReDoc**
   - Visit `http://localhost:8000/redoc`
   - Compare documentation styles
   - Note the differences

3. **OpenAPI Schema**
   - Visit `http://localhost:8000/openapi.json`
   - Examine the raw schema
   - Understand the structure

**Expected Learning:**
- Understand how FastAPI auto-generates docs
- See the interactive API testing interface
- Learn about OpenAPI specification

---

## Task 5: Add Path Parameters

Extend your app with path parameters:

1. Add user endpoint:
   ```python
   @app.get("/users/{user_id}")
   async def get_user(user_id: int):
       return {"user_id": user_id, "name": f"User {user_id}"}
   ```

2. Add item endpoint:
   ```python
   @app.get("/items/{item_id}")
   async def get_item(item_id: int, q: str = None):
       return {"item_id": item_id, "q": q}
   ```

3. **Test the New Endpoints**
   ```bash
   http GET http://localhost:8000/users/1
   http GET http://localhost:8000/users/42
   http GET http://localhost:8000/items/1
   http GET http://localhost:8000/items/1?q=test
   ```

**Expected Results:**
- Path parameters should be automatically converted to correct types
- Query parameters should work as optional values
- Type validation should work (e.g., non-integer user_id should return 422)

---

## Task 6: Add Request Body Handling

Create endpoints that accept request body:

1. **Create Pydantic Model**
   ```python
   from pydantic import BaseModel
   
   class Item(BaseModel):
       name: str
       price: float
       description: str = None
       tax: float = None
   ```

2. **Add POST Endpoint**
   ```python
   @app.post("/items/")
   async def create_item(item: Item):
       return {"item": item, "message": "Item created successfully"}
   ```

3. **Add PUT Endpoint**
   ```python
   @app.put("/items/{item_id}")
   async def update_item(item_id: int, item: Item):
       return {"item_id": item_id, "item": item, "message": "Item updated"}
   ```

4. **Test with HTTPie**
   ```bash
   http POST http://localhost:8000/items/ name="Laptop" price:=999.99
   http PUT http://localhost:8000/items/1 name="Updated Laptop" price:=899.99
   ```

**Expected Results:**
- Request body should be automatically validated
- Missing required fields should return 422 error
- Type validation should work (e.g., string for price should fail)

---

## Task 7: Error Handling

Add proper error handling:

1. **Add Custom Exception Handler**
   ```python
   from fastapi import HTTPException
   
   @app.get("/items/{item_id}")
   async def read_item(item_id: int):
       if item_id < 1:
           raise HTTPException(status_code=404, detail="Item not found")
       return {"item_id": item_id, "name": f"Item {item_id}"}
   ```

2. **Test Error Cases**
   ```bash
   http GET http://localhost:8000/items/0
   http GET http://localhost:8000/items/-1
   http GET http://localhost:8000/items/abc
   ```

**Expected Results:**
- Invalid IDs should return 404 with proper error message
- Type errors should return 422 validation error
- Error responses should be properly formatted

---

## Task 8: Code Organization

Organize your code properly:

1. **Create separate modules:**
   - `models.py` for Pydantic models
   - `routes.py` for route definitions
   - `main.py` for app initialization

2. **Import and use modules**
3. **Ensure the app still runs correctly**

**Expected Structure:**
```
main.py
models.py
routes.py
```

---

## Task 9: Add Requirements File

Create `requirements.txt`:

1. **Generate requirements file**
   ```bash
   pip freeze > requirements.txt
   ```

2. **Clean up requirements.txt** to include only necessary packages:
   ```
   fastapi>=0.68.0
   uvicorn>=0.15.0
   pydantic>=1.8.0
   ```

3. **Test fresh installation**
   ```bash
   pip uninstall -y fastapi uvicorn pydantic
   pip install -r requirements.txt
   ```

**Expected Results:**
- Fresh installation should work
- App should run without any import errors

---

## Task 10: Git Repository Setup

Initialize a git repository:

1. **Initialize git**
   ```bash
   git init
   git add .
   git commit -m "Initial commit: FastAPI setup complete"
   ```

2. **Create .gitignore**
   ```
   __pycache__/
   *.pyc
   .env
   venv/
   env/
   .venv/
   *.egg-info/
   ```

3. **Create README.md** with project description

**Expected Results:**
- Git repository should be properly initialized
- Only necessary files should be tracked
- README should explain the project

---

## Assignment: Complete FastAPI App

Build a complete FastAPI application with:

**Requirements:**
1. User management endpoints (CRUD operations)
2. Item management endpoints (CRUD operations)
3. Proper error handling
4. Request/response models
5. Query parameters for filtering
6. Path parameters for resource identification
7. Organized code structure
8. Complete documentation

**Endpoints to Implement:**
- `GET /` - Welcome message
- `GET /health` - Health check
- `GET /users` - List users (with pagination)
- `POST /users` - Create user
- `GET /users/{user_id}` - Get specific user
- `PUT /users/{user_id}` - Update user
- `DELETE /users/{user_id}` - Delete user
- `GET /items` - List items (with filters)
- `POST /items` - Create item
- `GET /items/{item_id}` - Get specific item
- `PUT /items/{item_id}` - Update item
- `DELETE /items/{item_id}` - Delete item

**Bonus Features:**
- Add response models
- Add query parameter validation
- Add proper status codes
- Add detailed error messages

---

## Advanced Challenge

If you complete the assignment early, try these challenges:

1. **Add authentication middleware**
2. **Add rate limiting**
3. **Add request logging**
4. **Add database integration (SQLite)**
5. **Add unit tests with pytest**
6. **Add Docker configuration**
7. **Add CI/CD pipeline (GitHub Actions)**

---

## Submission Checklist

- [ ] Virtual environment created and activated
- [ ] All required packages installed
- [ ] Basic FastAPI app created and running
- [ ] All endpoints tested with HTTPie/curl
- [ ] API documentation explored
- [ ] Path parameters implemented
- [ ] Request body handling implemented
- [ ] Error handling implemented
- [ ] Code properly organized
- [ ] requirements.txt created
- [ ] Git repository initialized
- [ ] Assignment completed
- [ ] All endpoints tested and working

**Next Day:** Routing Basics - Deep dive into HTTP methods, path parameters, and query parameters

---

## Troubleshooting

**Common Issues:**
1. **Port already in use** - Change port with `--port 8001`
2. **Import errors** - Check virtual environment activation
3. **Module not found** - Check file locations and imports
4. **CORS errors** - Will be covered in future lessons
5. **Type validation errors** - Check Pydantic models

**Getting Help:**
- Check FastAPI documentation
- Review error messages carefully
- Test endpoints incrementally
- Use Python debugger (`pdb`) if needed

---

## Resources for Today

- [FastAPI Tutorial - First Steps](https://fastapi.tiangolo.com/tutorial/first-steps/)
- [Python Virtual Environments](https://docs.python.org/3/library/venv.html)
- [HTTPie Documentation](https://httpie.io/docs)
- [Git Documentation](https://git-scm.com/doc)
