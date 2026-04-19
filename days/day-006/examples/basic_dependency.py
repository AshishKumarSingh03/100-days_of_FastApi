"""
Example 1: Basic Dependency
Demonstrates how to create and use basic dependencies with Depends().
"""

from fastapi import FastAPI, Depends
from pydantic import BaseModel
from typing import List, Dict

app = FastAPI()

# Mock database connection
class MockDatabase:
    def __init__(self):
        self.data = {
            1: {"id": 1, "name": "Item 1", "price": 10.99},
            2: {"id": 2, "name": "Item 2", "price": 20.50},
            3: {"id": 3, "name": "Item 3", "price": 30.75}
        }
        self.connection_count = 0
    
    def get_all(self) -> List[Dict]:
        return list(self.data.values())
    
    def get_by_id(self, item_id: int) -> Dict:
        return self.data.get(item_id)
    
    def close(self):
        print("Database connection closed")

# Database dependency - generator function for cleanup
async def get_db():
    """Create database connection and ensure cleanup"""
    db = MockDatabase()
    db.connection_count += 1
    print(f"Database connection #{db.connection_count} opened")
    
    try:
        yield db  # FastAPI injects this to endpoints
    finally:
        db.close()  # Always executed after response

# Item model
class Item(BaseModel):
    id: int
    name: str
    price: float

# Endpoints using the database dependency
@app.get("/items/", response_model=List[Item])
async def list_items(db: MockDatabase = Depends(get_db)):
    """List all items using database dependency"""
    return db.get_all()

@app.get("/items/{item_id}", response_model=Item)
async def get_item(item_id: int, db: MockDatabase = Depends(get_db)):
    """Get specific item using database dependency"""
    item = db.get_by_id(item_id)
    if not item:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Item not found")
    return item

# Multiple endpoints can reuse the same dependency
@app.get("/items/{item_id}/price")
async def get_item_price(item_id: int, db: MockDatabase = Depends(get_db)):
    """Get item price using same database dependency"""
    item = db.get_by_id(item_id)
    if not item:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Item not found")
    return {"item_id": item_id, "price": item["price"]}

# To run: uvicorn basic_dependency:app --reload
