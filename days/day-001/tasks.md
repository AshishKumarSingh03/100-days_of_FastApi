# Day 001 - Tasks

Complete the following hands-on tasks to build your first FastAPI application.

## Task 1: Environment Setup

Set up a clean, isolated Python environment for the course:

1. Create a virtual environment using `venv` or `conda`
2. Install FastAPI and Uvicorn with extras
3. Verify installation by checking versions
4. Create a basic `requirements.txt` file

**Expected Output:** Working Python environment with FastAPI installed

---

## Task 2: Create Your First API Endpoint

Build a simple "Hello World" API:

1. Create a new file `main.py`
2. Initialize a FastAPI application instance
3. Add a root endpoint (`/`) that returns a welcome message
4. Run the server with auto-reload enabled
5. Test the endpoint in your browser or using curl

**Expected Output:** Running API server responding at `http://localhost:8000/`

---

## Task 3: Path Parameters with Type Validation

Create an endpoint that accepts and validates path parameters:

1. Add endpoint `GET /users/{user_id}` 
2. Ensure `user_id` is an integer (FastAPI should auto-validate)
3. Return a user object with `id`, `name`, and `email`
4. Test with valid and invalid values to see validation in action

**Expected Output:** 
- Valid: `/users/123` → `{"id": 123, "name": "John", "email": "john@example.com"}`
- Invalid: `/users/abc` → Automatic 422 validation error

---

## Task 4: Query Parameters with Defaults

Implement filtering and pagination parameters:

1. Modify the users endpoint to accept query params: `skip` and `limit`
2. Set default values: `skip=0`, `limit=10`
3. Add optional query param `active` (boolean, default `None`)
4. Return paginated results based on these parameters

**Test URLs:**
- `/users?skip=0&limit=5`
- `/users?limit=20&active=true`
- `/users` (should use defaults)

**Expected Output:** Paginated user lists with proper defaults

---

## Task 5: POST Endpoint with Request Body

Create an endpoint to accept JSON data:

1. Add endpoint `POST /users/`
2. Define a Pydantic model for request body with:
   - `name: str`
   - `email: str`
   - `age: int | None = None` (optional field)
3. Return the created user with an auto-generated ID
4. Test using curl or Postman with JSON payload

**Expected Input:**
```json
{
  "name": "Alice",
  "email": "alice@example.com",
  "age": 25
}
```

**Expected Output:** Created user object with assigned ID

---

## Task 6: Explore Auto-Generated Documentation

FastAPI provides interactive docs out of the box:

1. Open `http://localhost:8000/docs` (Swagger UI)
2. Test all endpoints interactively
3. View the generated OpenAPI schema at `/openapi.json`
4. Check ReDoc interface at `/redoc`

**Deliverable:** Screenshot or description of the documentation interface

---

## 🧪 Assignment

Build a **Book Library API** with the following endpoints:

1. `GET /books` - List all books (with pagination: `skip`, `limit`)
2. `GET /books/{book_id}` - Get a specific book
3. `POST /books/` - Add a new book (accepts `title`, `author`, `year`, `genre`)

**Requirements:**
- Use appropriate data types
- Implement basic validation through type hints
- Test all endpoints via Swagger UI

---

## 🚀 Advanced Challenge

Enhance the Book Library API:

1. Add query parameter `genre` to filter books by genre
2. Add query parameter `min_year` to filter books published after a certain year
3. Return a 404 error if a book_id doesn't exist
4. Validate that `year` is between 1000 and current year

**Hint:** Use `HTTPException` from FastAPI for custom error responses

---

## Submission Checklist

- [ ] Virtual environment created and activated
- [ ] All 6 tasks completed and tested
- [ ] Assignment implemented
- [ ] Screenshots of Swagger UI documentation
- [ ] Code pushed to GitHub (optional)

**Next Day:** Routing Basics (GET, POST, Path, Query Params) - Deep dive into HTTP methods and advanced routing patterns
