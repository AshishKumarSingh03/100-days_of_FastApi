"""
Example 1: Basic FastAPI Application
This is the simplest FastAPI application you can create.
"""

from fastapi import FastAPI

# Create FastAPI app instance
app = FastAPI()

# Define a route using the @app.get decorator
@app.get("/")
async def root():
    """Root endpoint that returns a simple JSON response"""
    return {"message": "Hello World"}

# Define another route with path parameter
@app.get("/items/{item_id}")
async def read_item(item_id: int, q: str = None):
    """
    Read an item by ID with optional query parameter
    
    Args:
        item_id: The ID of the item (automatically converted to int)
        q: Optional query parameter for searching
    
    Returns:
        JSON response with the item_id and query parameter
    """
    return {"item_id": item_id, "q": q}

# To run this app:
# uvicorn hello_world:app --reload
