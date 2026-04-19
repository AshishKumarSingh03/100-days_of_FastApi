# Example 3: Query Parameters with Defaults
from fastapi import FastAPI

app = FastAPI(title="Query Parameters Demo")


@app.get("/products")
async def list_products(
    skip: int = 0,
    limit: int = 10,
    category: str | None = None,
    in_stock: bool = False
):
    """
    List products with filtering and pagination
    
    Query parameters:
    - skip: Number of items to skip (default: 0)
    - limit: Max items to return (default: 10)
    - category: Filter by category (optional)
    - in_stock: Filter by availability (default: False)
    
    Examples:
    - /products?skip=0&limit=5
    - /products?category=electronics&in_stock=true
    - /products (uses defaults)
    """
    # Mock data
    products = [
        {"id": i, "name": f"Product {i}", "price": i * 100, "in_stock": i % 2 == 0}
        for i in range(1, 101)
    ]
    
    # Apply filters
    if category:
        products = [p for p in products if category in p["name"]]
    
    if in_stock:
        products = [p for p in products if p["in_stock"]]
    
    # Apply pagination
    paginated = products[skip:skip + limit]
    
    return {
        "items": paginated,
        "total": len(products),
        "skip": skip,
        "limit": limit
    }


@app.get("/search")
async def search(
    q: str,
    page: int = 1,
    page_size: int = 20
):
    """
    Search endpoint with query parameter 'q'
    
    Examples:
    - /search?q=laptop&page=1&page_size=10
    """
    return {
        "query": q,
        "page": page,
        "page_size": page_size,
        "results": []  # Mock empty results
    }


# Run with: uvicorn example3:app --reload
