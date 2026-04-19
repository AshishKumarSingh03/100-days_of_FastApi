# Day 000 - Setup and Introduction

**Welcome to 100 Days of FastAPI!** This day covers the essential setup and introduces you to the FastAPI ecosystem.

## Course Overview

This 100-day journey will take you from FastAPI beginner to advanced practitioner, covering:

- **Days 1-10**: FastAPI Fundamentals
- **Days 11-20**: Database Integration
- **Days 21-30**: Authentication & Security
- **Days 31-40**: Advanced Patterns
- **Days 41-50**: Performance & Optimization
- **Days 51-60**: Testing & Deployment
- **Days 61-70**: Real-world Projects
- **Days 71-80**: Advanced Features
- **Days 81-90**: Microservices & Architecture
- **Days 91-100**: Capstone Projects

## Prerequisites

- Python 3.8+ installed
- Basic understanding of Python
- Command line familiarity
- Text editor or IDE

## Setup Instructions

### 1. Environment Setup

```bash
# Create virtual environment
python -m venv fastapi_env

# Activate virtual environment
# On Windows:
fastapi_env\Scripts\activate
# On macOS/Linux:
source fastapi_env/bin/activate

# Upgrade pip
pip install --upgrade pip
```

### 2. Install Dependencies

```bash
# Install FastAPI and Uvicorn
pip install fastapi uvicorn

# Install additional development tools
pip install httpie  # For testing APIs
pip install black  # For code formatting
pip install pytest  # For testing
```

### 3. Verify Installation

```bash
# Check FastAPI version
python -c "import fastapi; print(fastapi.__version__)"

# Check Uvicorn version
python -c "import uvicorn; print(uvicorn.__version__)"
```

## Project Structure

Each day follows this structure:

```
day-XXX/
  README.md          # Theory and concepts
  tasks.md           # Practical exercises
  examples/          # Code examples
  solution/          # Complete solutions
    main.py         # Main implementation
  requirements.txt   # Dependencies
```

## Learning Methodology

### Daily Structure

1. **Theory (30%)**: Read the README.md to understand concepts
2. **Practice (40%)**: Complete tasks in tasks.md
3. **Examples (20%)**: Study provided examples
4. **Solution (10%)**: Compare with reference solution

### Best Practices

- **Code First**: Always write code before reading solutions
- **Experiment**: Modify examples to understand behavior
- **Document**: Add comments to your code
- **Test**: Verify your implementations work correctly

## FastAPI Quick Start

### Your First FastAPI App

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello World"}

@app.get("/items/{item_id}")
async def read_item(item_id: int, q: str = None):
    return {"item_id": item_id, "q": q}
```

### Running the App

```bash
# Save as main.py and run:
uvicorn main:app --reload

# Visit http://localhost:8000/docs for interactive API docs
```

## Key FastAPI Concepts

### 1. Path Operations

- `@app.get()`: Read data
- `@app.post()`: Create data
- `@app.put()`: Update data
- `@app.delete()`: Delete data

### 2. Path Parameters

```python
@app.get("/users/{user_id}")
async def get_user(user_id: int):
    return {"user_id": user_id}
```

### 3. Query Parameters

```python
@app.get("/users/")
async def list_users(skip: int = 0, limit: int = 10):
    return {"skip": skip, "limit": limit}
```

### 4. Request Body

```python
from pydantic import BaseModel

class Item(BaseModel):
    name: str
    price: float

@app.post("/items/")
async def create_item(item: Item):
    return {"item": item}
```

## Development Tools

### Essential Tools

1. **FastAPI**: Web framework
2. **Uvicorn**: ASGI server
3. **Pydantic**: Data validation
4. **HTTPie**: API testing
5. **Black**: Code formatting
6. **Pytest**: Testing framework

### IDE Recommendations

- **VS Code**: With Python extension
- **PyCharm**: Professional edition recommended
- **Sublime Text**: With Python packages

## API Documentation

FastAPI automatically generates interactive API documentation:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## Testing Your APIs

### Using HTTPie

```bash
# GET request
http GET http://localhost:8000/users/1

# POST request
http POST http://localhost:8000/items name="Laptop" price:=999.99

# PUT request
http PUT http://localhost:8000/items/1 name="Updated Laptop" price:=899.99
```

### Using curl

```bash
# GET request
curl http://localhost:8000/users/1

# POST request
curl -X POST http://localhost:8000/items \
  -H "Content-Type: application/json" \
  -d '{"name": "Laptop", "price": 999.99}'
```

## Common FastAPI Patterns

### 1. Error Handling

```python
from fastapi import HTTPException

@app.get("/items/{item_id}")
async def read_item(item_id: int):
    if item_id < 1:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"item_id": item_id}
```

### 2. Response Models

```python
from pydantic import BaseModel

class ItemResponse(BaseModel):
    id: int
    name: str
    price: float

@app.get("/items/{item_id}", response_model=ItemResponse)
async def read_item(item_id: int):
    return {"id": item_id, "name": "Item", "price": 99.99}
```

## Next Steps

Tomorrow we'll dive into **Routing Basics** where you'll learn:

- HTTP methods (GET, POST, PUT, DELETE)
- Path parameters
- Query parameters
- Request body handling

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [FastAPI GitHub](https://github.com/tiangolo/fastapi)
- [Python Official Docs](https://docs.python.org/3/)
- [Uvicorn Documentation](https://www.uvicorn.org/)

## Community

- [FastAPI Discord](https://discord.gg/VQjSZaeJmf)
- [Stack Overflow](https://stackoverflow.com/questions/tagged/fastapi)
- [Reddit r/FastAPI](https://www.reddit.com/r/FastAPI/)

---

**Remember**: The journey of a thousand miles begins with a single step. Today is your first step into the exciting world of FastAPI!
