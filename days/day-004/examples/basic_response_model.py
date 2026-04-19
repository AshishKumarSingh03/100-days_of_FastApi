"""
Example 1: Basic Response Model
Demonstrates how to use separate request and response models to control API output.
"""

from fastapi import FastAPI
from pydantic import BaseModel
from datetime import datetime
from typing import List

app = FastAPI()

# Request model - includes internal fields
class ProductCreate(BaseModel):
    name: str
    price: float
    cost: float  # Internal field - should not be exposed

# Response model - excludes sensitive/internal fields
class ProductResponse(BaseModel):
    id: int
    name: str
    price: float
    created_at: datetime

# In-memory storage
products = []
next_id = 1

@app.post("/products/", response_model=ProductResponse)
async def create_product(product: ProductCreate):
    """Create a product - cost is stored but never exposed"""
    global next_id
    
    # Store the product with internal cost
    stored_product = {
        "id": next_id,
        "name": product.name,
        "price": product.price,
        "cost": product.cost,  # Internal field
        "created_at": datetime.now()
    }
    products.append(stored_product)
    
    # Return response without exposing cost
    response = ProductResponse(
        id=stored_product["id"],
        name=stored_product["name"],
        price=stored_product["price"],
        created_at=stored_product["created_at"]
    )
    next_id += 1
    return response

@app.get("/products/{product_id}", response_model=ProductResponse)
async def get_product(product_id: int):
    """Get a product - cost is never exposed in response"""
    product = next((p for p in products if p["id"] == product_id), None)
    if not product:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Product not found")
    
    return ProductResponse(
        id=product["id"],
        name=product["name"],
        price=product["price"],
        created_at=product["created_at"]
    )

# To run: uvicorn basic_response_model:app --reload
