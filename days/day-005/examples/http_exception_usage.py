"""
Example 2: HTTPException Usage
Demonstrates how to raise HTTPExceptions for different error scenarios.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from enum import Enum
from datetime import datetime
from typing import Optional

app = FastAPI()

class OrderStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class Order(BaseModel):
    id: int
    customer_name: str
    total: float
    status: OrderStatus
    created_at: datetime

class OrderCreate(BaseModel):
    customer_name: str
    total: float

# In-memory storage
orders_db = {}
next_id = 1

@app.get("/orders/{order_id}", response_model=Order)
async def get_order(order_id: int):
    """Get order - raises 404 if not found"""
    order = orders_db.get(order_id)
    if not order:
        raise HTTPException(
            status_code=404,
            detail=f"Order {order_id} not found"
        )
    return order

@app.post("/orders/", response_model=Order, status_code=201)
async def create_order(order: OrderCreate):
    """Create order - raises 400 if total is negative"""
    if order.total < 0:
        raise HTTPException(
            status_code=400,
            detail="Order total cannot be negative"
        )
    
    global next_id
    new_order = Order(
        id=next_id,
        customer_name=order.customer_name,
        total=order.total,
        status=OrderStatus.PENDING,
        created_at=datetime.now()
    )
    orders_db[next_id] = new_order
    next_id += 1
    return new_order

@app.put("/orders/{order_id}/cancel")
async def cancel_order(order_id: int):
    """Cancel order - raises 404 if not found, 403 if completed"""
    order = orders_db.get(order_id)
    if not order:
        raise HTTPException(
            status_code=404,
            detail=f"Order {order_id} not found"
        )
    
    if order.status == OrderStatus.COMPLETED:
        raise HTTPException(
            status_code=403,
            detail="Cannot cancel completed order"
        )
    
    if order.status == OrderStatus.CANCELLED:
        raise HTTPException(
            status_code=400,
            detail="Order is already cancelled"
        )
    
    order.status = OrderStatus.CANCELLED
    return {"message": f"Order {order_id} cancelled successfully"}

@app.put("/orders/{order_id}/complete")
async def complete_order(order_id: int):
    """Complete order - raises 404 if not found"""
    order = orders_db.get(order_id)
    if not order:
        raise HTTPException(
            status_code=404,
            detail=f"Order {order_id} not found"
        )
    
    if order.status != OrderStatus.PENDING:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot complete order with status '{order.status}'"
        )
    
    order.status = OrderStatus.COMPLETED
    return {"message": f"Order {order_id} completed successfully"}

# Example of validation error (automatic 422)
@app.post("/orders/bad")
async def create_bad_order(order: dict):
    """This will cause validation error if order doesn't match expected structure"""
    # FastAPI will automatically raise 422 for invalid data
    pass

# To run: uvicorn http_exception_usage:app --reload
