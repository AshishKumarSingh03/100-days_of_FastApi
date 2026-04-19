"""
Example 1: Proper Status Codes
Demonstrates correct HTTP status codes for CRUD operations.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List

app = FastAPI()

class Item(BaseModel):
    id: int
    name: str
    price: float

class ItemCreate(BaseModel):
    name: str
    price: float

# In-memory storage
items_db = {}
next_id = 1

@app.get("/items/", response_model=List[Item], status_code=200)
async def list_items():
    """List all items - 200 OK"""
    return list(items_db.values())

@app.get("/items/{item_id}", response_model=Item, status_code=200)
async def get_item(item_id: int):
    """Get specific item - 200 OK or 404 Not Found"""
    item = items_db.get(item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

@app.post("/items/", response_model=Item, status_code=201)
async def create_item(item: ItemCreate):
    """Create item - 201 Created"""
    global next_id
    
    new_item = Item(
        id=next_id,
        name=item.name,
        price=item.price
    )
    items_db[next_id] = new_item
    next_id += 1
    return new_item

@app.put("/items/{item_id}", response_model=Item, status_code=200)
async def update_item(item_id: int, item: ItemCreate):
    """Update item - 200 OK or 404 Not Found"""
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")
    
    updated_item = Item(
        id=item_id,
        name=item.name,
        price=item.price
    )
    items_db[item_id] = updated_item
    return updated_item

@app.delete("/items/{item_id}", status_code=204)
async def delete_item(item_id: int):
    """Delete item - 204 No Content"""
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")
    
    del items_db[item_id]
    # No response body for 204

# To run: uvicorn proper_status_codes:app --reload
