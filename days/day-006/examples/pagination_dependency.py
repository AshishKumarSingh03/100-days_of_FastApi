"""
Example 3: Pagination Dependency
Demonstrates how to create reusable pagination dependencies.
"""

from fastapi import FastAPI, Depends, Query
from pydantic import BaseModel
from typing import List, Dict

app = FastAPI()

# Pagination dependency
async def get_pagination(
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(10, ge=1, le=100, description="Number of items to return")
) -> Dict[str, int]:
    """Extract and validate pagination parameters"""
    return {"skip": skip, "limit": limit}

# Enhanced pagination with total count
class PaginationParams:
    def __init__(
        self,
        skip: int = Query(0, ge=0, description="Number of items to skip"),
        limit: int = Query(10, ge=1, le=100, description="Number of items to return")
    ):
        self.skip = skip
        self.limit = limit
    
    @property
    def page(self) -> int:
        """Calculate current page (1-based)"""
        return (self.skip // self.limit) + 1
    
    def calculate_offset(self, page: int) -> int:
        """Calculate offset for given page"""
        return (page - 1) * self.limit

# Mock data
items_db = [
    {"id": i, "name": f"Item {i}", "price": i * 10.0}
    for i in range(1, 101)  # 100 items
]

# Models
class Item(BaseModel):
    id: int
    name: str
    price: float

class PaginatedResponse(BaseModel):
    items: List[Item]
    total: int
    skip: int
    limit: int
    has_next: bool
    has_prev: bool

# Endpoints using pagination dependencies
@app.get("/items/", response_model=List[Item])
async def list_items(pagination: Dict = Depends(get_pagination)):
    """List items with basic pagination"""
    return items_db[pagination["skip"]:pagination["skip"] + pagination["limit"]]

@app.get("/items/paginated/", response_model=PaginatedResponse)
async def list_items_paginated(
    pagination: PaginationParams = Depends(PaginationParams)
):
    """List items with detailed pagination info"""
    items = items_db[pagination.skip:pagination.skip + pagination.limit]
    total = len(items_db)
    
    return PaginatedResponse(
        items=items,
        total=total,
        skip=pagination.skip,
        limit=pagination.limit,
        has_next=pagination.skip + pagination.limit < total,
        has_prev=pagination.skip > 0
    )

@app.get("/items/paginated/info")
async def get_pagination_info(pagination: PaginationParams = Depends(PaginationParams)):
    """Get pagination information without returning items"""
    total = len(items_db)
    total_pages = (total + pagination.limit - 1) // pagination.limit
    
    return {
        "current_page": pagination.page,
        "skip": pagination.skip,
        "limit": pagination.limit,
        "total_items": total,
        "total_pages": total_pages,
        "has_next": pagination.page < total_pages,
        "has_prev": pagination.page > 1
    }

# Search with pagination
async def get_search_pagination(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    search: str = Query(None, description="Search term")
) -> Dict:
    """Pagination with search parameters"""
    return {"skip": skip, "limit": limit, "search": search}

@app.get("/items/search/", response_model=List[Item])
async def search_items(search_params: Dict = Depends(get_search_pagination)):
    """Search items with pagination"""
    filtered_items = items_db
    
    if search_params["search"]:
        search_term = search_params["search"].lower()
        filtered_items = [
            item for item in items_db
            if search_term in item["name"].lower()
        ]
    
    return filtered_items[search_params["skip"]:search_params["skip"] + search_params["limit"]]

# To run: uvicorn pagination_dependency:app --reload
