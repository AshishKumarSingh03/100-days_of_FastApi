# Example: All HTTP Methods in FastAPI
from fastapi import FastAPI, status
from pydantic import BaseModel

app = FastAPI(title="HTTP Methods Demo")

# Mock database
products = []
next_id = 1


class ProductBase(BaseModel):
    name: str
    price: float
    description: str | None = None
    category: str


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: str | None = None
    price: float | None = None
    description: str | None = None
    category: str | None = None


@app.get("/products/", status_code=status.HTTP_200_OK)
async def list_products(skip: int = 0, limit: int = 10):
    """GET - Retrieve list of products"""
    return products[skip:skip + limit]


@app.get("/products/{product_id}")
async def get_product(product_id: int):
    """GET - Retrieve specific product"""
    for product in products:
        if product["id"] == product_id:
            return product
    return {"error": "Product not found"}


@app.post("/products/", status_code=status.HTTP_201_CREATED)
async def create_product(product: ProductCreate):
    """POST - Create new product"""
    global next_id
    new_product = product.model_dump()
    new_product["id"] = next_id
    products.append(new_product)
    next_id += 1
    return new_product


@app.put("/products/{product_id}")
async def replace_product(product_id: int, product: ProductCreate):
    """PUT - Replace entire product"""
    for i, p in enumerate(products):
        if p["id"] == product_id:
            products[i] = product.model_dump()
            products[i]["id"] = product_id
            return products[i]
    return {"error": "Product not found"}


@app.patch("/products/{product_id}")
async def update_product(product_id: int, product: ProductUpdate):
    """PATCH - Partial update"""
    for p in products:
        if p["id"] == product_id:
            update_data = product.model_dump(exclude_unset=True)
            p.update(update_data)
            return p
    return {"error": "Product not found"}


@app.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(product_id: int):
    """DELETE - Remove product"""
    for i, p in enumerate(products):
        if p["id"] == product_id:
            del products[i]
            return None
    return {"error": "Product not found"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
