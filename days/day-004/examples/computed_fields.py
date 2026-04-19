"""
Example 2: Computed Fields
Demonstrates how to use @computed_field to create derived data in responses.
"""

from fastapi import FastAPI
from pydantic import BaseModel, computed_field
from typing import List

app = FastAPI()

class CartItem(BaseModel):
    product_name: str
    unit_price: float
    quantity: int
    
    @computed_field
    def total(self) -> float:
        """Computed field: total price for this item"""
        return self.unit_price * self.quantity

class CartResponse(BaseModel):
    items: List[CartItem]
    
    @computed_field
    def subtotal(self) -> float:
        """Computed field: sum of all item totals"""
        return sum(item.total for item in self.items)
    
    @computed_field
    def tax(self) -> float:
        """Computed field: 8% tax on subtotal"""
        return self.subtotal * 0.08
    
    @computed_field
    def total(self) -> float:
        """Computed field: final total including tax"""
        return self.subtotal + self.tax

# Sample cart data
sample_cart = CartResponse(
    items=[
        CartItem(product_name="Laptop", unit_price=999.99, quantity=1),
        CartItem(product_name="Mouse", unit_price=29.99, quantity=2),
        CartItem(product_name="Keyboard", unit_price=79.99, quantity=1)
    ]
)

@app.get("/cart/", response_model=CartResponse)
async def get_cart():
    """Get shopping cart with computed totals"""
    return sample_cart

@app.post("/cart/items/", response_model=CartResponse)
async def add_item(item: CartItem):
    """Add item to cart and return updated cart with computed totals"""
    sample_cart.items.append(item)
    return sample_cart

# To run: uvicorn computed_fields:app --reload
