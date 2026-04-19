"""
Day 038 Solution: Search & Filtering Strategies
Demonstrates advanced search and filtering techniques.
"""

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import re

app = FastAPI(
    title="Search & Filtering Strategies",
    description="Advanced search and filtering demonstration",
    version="1.0.0"
)

# Enums
class SearchType(str, Enum):
    FULL_TEXT = "full_text"
    FUZZY = "fuzzy"
    EXACT = "exact"
    REGEX = "regex"
    WILDCARD = "wildcard"

class FilterOperator(str, Enum):
    EQUALS = "equals"
    NOT_EQUALS = "not_equals"
    GREATER_THAN = "greater_than"
    LESS_THAN = "less_than"
    GREATER_EQUAL = "greater_equal"
    LESS_EQUAL = "less_equal"
    CONTAINS = "contains"
    STARTS_WITH = "starts_with"
    ENDS_WITH = "ends_with"
    IN = "in"
    NOT_IN = "not_in"

class SortOrder(str, Enum):
    ASC = "asc"
    DESC = "desc"

# Models
class Product(BaseModel):
    id: int
    name: str
    description: str
    price: float
    category: str
    tags: List[str]
    in_stock: bool
    rating: float
    created_at: datetime = Field(default_factory=datetime.now)

class SearchQuery(BaseModel):
    query: str
    search_type: SearchType = SearchType.FULL_TEXT
    fields: List[str] = []
    limit: int = 50
    offset: int = 0

class Filter(BaseModel):
    field: str
    operator: FilterOperator
    value: Any

class Sort(BaseModel):
    field: str
    order: SortOrder = SortOrder.ASC

class SearchRequest(BaseModel):
    query: Optional[str] = None
    search_type: SearchType = SearchType.FULL_TEXT
    filters: List[Filter] = []
    sort: List[Sort] = []
    limit: int = 50
    offset: int = 0

class SearchResult(BaseModel):
    items: List[Dict[str, Any]]
    total_count: int
    page_count: int
    current_page: int
    search_time: float

# Search Engine
class SearchEngine:
    def __init__(self):
        self.products = {}
        self.index = {}  # Simple inverted index
        self.next_id = 1
    
    def add_product(self, name: str, description: str, price: float, 
                   category: str, tags: List[str], in_stock: bool, rating: float) -> Product:
        """Add product to search index"""
        product_id = self.next_id
        self.next_id += 1
        
        product = Product(
            id=product_id,
            name=name,
            description=description,
            price=price,
            category=category,
            tags=tags,
            in_stock=in_stock,
            rating=rating
        )
        
        self.products[product_id] = product
        self._update_index(product)
        
        return product
    
    def _update_index(self, product: Product):
        """Update search index with product data"""
        # Create searchable text
        searchable_text = f"{product.name} {product.description} {product.category} {' '.join(product.tags)}"
        
        # Tokenize and index
        words = re.findall(r'\w+', searchable_text.lower())
        
        for word in words:
            if word not in self.index:
                self.index[word] = []
            
            if product_id not in self.index[word]:
                self.index[word].append(product_id)
    
    def search(self, request: SearchRequest) -> SearchResult:
        """Perform search with filters and sorting"""
        start_time = datetime.now()
        
        # Start with all products
        candidate_ids = list(self.products.keys())
        
        # Apply text search
        if request.query:
            candidate_ids = self._apply_text_search(request.query, request.search_type, candidate_ids)
        
        # Apply filters
        for filter_condition in request.filters:
            candidate_ids = self._apply_filter(filter_condition, candidate_ids)
        
        # Apply sorting
        sorted_products = self._apply_sorting(request.sort, candidate_ids)
        
        # Apply pagination
        total_count = len(sorted_products)
        page_count = (total_count + request.limit - 1) // request.limit
        paginated_products = sorted_products[request.offset:request.offset + request.limit]
        
        search_time = (datetime.now() - start_time).total_seconds()
        
        return SearchResult(
            items=[self.products[pid].dict() for pid in paginated_products],
            total_count=total_count,
            page_count=page_count,
            current_page=request.offset // request.limit + 1,
            search_time=search_time
        )
    
    def _apply_text_search(self, query: str, search_type: SearchType, candidate_ids: List[int]) -> List[int]:
        """Apply text search based on type"""
        if not query:
            return candidate_ids
        
        query_lower = query.lower()
        matching_ids = set()
        
        for product_id in candidate_ids:
            product = self.products[product_id]
            
            if search_type == SearchType.FULL_TEXT:
                # Full text search
                searchable_text = f"{product.name} {product.description} {product.category} {' '.join(product.tags)}".lower()
                if query_lower in searchable_text:
                    matching_ids.add(product_id)
            
            elif search_type == SearchType.EXACT:
                # Exact match
                if query_lower in [product.name.lower(), product.description.lower(), product.category.lower()]:
                    matching_ids.add(product_id)
            
            elif search_type == SearchType.FUZZY:
                # Simple fuzzy search (Levenshtein distance simulation)
                if self._fuzzy_match(query_lower, product.name.lower(), 1):
                    matching_ids.add(product_id)
                elif self._fuzzy_match(query_lower, product.description.lower(), 2):
                    matching_ids.add(product_id)
            
            elif search_type == SearchType.REGEX:
                # Regex search
                try:
                    pattern = re.compile(query, re.IGNORECASE)
                    searchable_text = f"{product.name} {product.description} {product.category} {' '.join(product.tags)}"
                    if pattern.search(searchable_text):
                        matching_ids.add(product_id)
                except re.error:
                    pass  # Invalid regex, skip
            
            elif search_type == SearchType.WILDCARD:
                # Wildcard search (simple * and ? support)
                pattern = query_lower.replace('*', '.*').replace('?', '.')
                try:
                    regex = re.compile(f"^{pattern}$", re.IGNORECASE)
                    if regex.search(product.name.lower()) or regex.search(product.description.lower()):
                        matching_ids.add(product_id)
                except re.error:
                    pass
        
        return list(matching_ids)
    
    def _fuzzy_match(self, query: str, text: str, max_distance: int) -> bool:
        """Simple fuzzy matching (approximate Levenshtein distance)"""
        if len(query) == 0:
            return len(text) <= max_distance
        
        if len(text) == 0:
            return len(query) <= max_distance
        
        if abs(len(query) - len(text)) > max_distance:
            return False
        
        # Simple character matching
        matches = 0
        for i, char in enumerate(query):
            if i < len(text) and char == text[i]:
                matches += 1
        
        return matches >= len(query) - max_distance
    
    def _apply_filter(self, filter_condition: Filter, candidate_ids: List[int]) -> List[int]:
        """Apply filter condition"""
        filtered_ids = []
        
        for product_id in candidate_ids:
            product = self.products[product_id]
            field_value = self._get_field_value(product, filter_condition.field)
            
            if self._evaluate_filter(field_value, filter_condition.operator, filter_condition.value):
                filtered_ids.append(product_id)
        
        return filtered_ids
    
    def _get_field_value(self, product: Product, field: str) -> Any:
        """Get field value from product"""
        if field == "name":
            return product.name
        elif field == "description":
            return product.description
        elif field == "price":
            return product.price
        elif field == "category":
            return product.category
        elif field == "tags":
            return product.tags
        elif field == "in_stock":
            return product.in_stock
        elif field == "rating":
            return product.rating
        elif field == "created_at":
            return product.created_at
        else:
            return None
    
    def _evaluate_filter(self, field_value: Any, operator: FilterOperator, filter_value: Any) -> bool:
        """Evaluate filter condition"""
        if field_value is None:
            return False
        
        if operator == FilterOperator.EQUALS:
            return field_value == filter_value
        elif operator == FilterOperator.NOT_EQUALS:
            return field_value != filter_value
        elif operator == FilterOperator.GREATER_THAN:
            return field_value > filter_value
        elif operator == FilterOperator.LESS_THAN:
            return field_value < filter_value
        elif operator == FilterOperator.GREATER_EQUAL:
            return field_value >= filter_value
        elif operator == FilterOperator.LESS_EQUAL:
            return field_value <= filter_value
        elif operator == FilterOperator.CONTAINS:
            if isinstance(field_value, str):
                return filter_value in field_value
            elif isinstance(field_value, list):
                return filter_value in field_value
            return False
        elif operator == FilterOperator.STARTS_WITH:
            if isinstance(field_value, str):
                return field_value.startswith(filter_value)
            return False
        elif operator == FilterOperator.ENDS_WITH:
            if isinstance(field_value, str):
                return field_value.endswith(filter_value)
            return False
        elif operator == FilterOperator.IN:
            return field_value in filter_value
        elif operator == FilterOperator.NOT_IN:
            return field_value not in filter_value
        
        return False
    
    def _apply_sorting(self, sort_conditions: List[Sort], candidate_ids: List[int]) -> List[int]:
        """Apply sorting to results"""
        if not sort_conditions:
            return candidate_ids
        
        # Get products for sorting
        products = [self.products[pid] for pid in candidate_ids]
        
        # Apply multiple sort conditions
        for sort_condition in reversed(sort_conditions):  # Reverse for correct precedence
            reverse_order = sort_condition.order == SortOrder.DESC
            
            if sort_condition.field == "name":
                products.sort(key=lambda p: p.name.lower(), reverse=reverse_order)
            elif sort_condition.field == "price":
                products.sort(key=lambda p: p.price, reverse=reverse_order)
            elif sort_condition.field == "rating":
                products.sort(key=lambda p: p.rating, reverse=reverse_order)
            elif sort_condition.field == "created_at":
                products.sort(key=lambda p: p.created_at, reverse=reverse_order)
        
        return [p.id for p in products]

# Initialize search engine
search_engine = SearchEngine()

# API Endpoints
@app.post("/products", response_model=Product)
async def add_product(
    name: str,
    description: str,
    price: float,
    category: str,
    tags: List[str],
    in_stock: bool,
    rating: float
):
    """Add product to search index"""
    product = search_engine.add_product(name, description, price, category, tags, in_stock, rating)
    return product

@app.post("/search", response_model=SearchResult)
async def search_products(request: SearchRequest):
    """Search products with advanced filtering"""
    result = search_engine.search(request)
    return result

@app.get("/search/simple")
async def simple_search(
    q: str = Query(None, description="Search query"),
    category: str = Query(None, description="Filter by category"),
    min_price: float = Query(None, description="Minimum price"),
    max_price: float = Query(None, description="Maximum price"),
    in_stock: bool = Query(None, description="Filter by stock status"),
    min_rating: float = Query(None, description="Minimum rating"),
    sort_by: str = Query("name", description="Sort field"),
    sort_order: SortOrder = Query(SortOrder.ASC, description="Sort order"),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    """Simple search with query parameters"""
    
    # Build search request
    filters = []
    
    if category:
        filters.append(Filter(field="category", operator=FilterOperator.EQUALS, value=category))
    
    if min_price is not None:
        filters.append(Filter(field="price", operator=FilterOperator.GREATER_EQUAL, value=min_price))
    
    if max_price is not None:
        filters.append(Filter(field="price", operator=FilterOperator.LESS_EQUAL, value=max_price))
    
    if in_stock is not None:
        filters.append(Filter(field="in_stock", operator=FilterOperator.EQUALS, value=in_stock))
    
    if min_rating is not None:
        filters.append(Filter(field="rating", operator=FilterOperator.GREATER_EQUAL, value=min_rating))
    
    sort_conditions = [Sort(field=sort_by, order=sort_order)]
    
    request = SearchRequest(
        query=q,
        filters=filters,
        sort=sort_conditions,
        limit=limit,
        offset=offset
    )
    
    return search_engine.search(request)

@app.get("/search/suggestions")
async def get_search_suggestions(q: str = Query(..., min_length=2), limit: int = Query(5, ge=1, le=10)):
    """Get search suggestions"""
    suggestions = set()
    
    # Search in names, categories, and tags
    for product in search_engine.products.values():
        q_lower = q.lower()
        
        # Name suggestions
        if q_lower in product.name.lower():
            suggestions.add(product.name)
        
        # Category suggestions
        if q_lower in product.category.lower():
            suggestions.add(product.category)
        
        # Tag suggestions
        for tag in product.tags:
            if q_lower in tag.lower():
                suggestions.add(tag)
    
    return {"suggestions": list(suggestions)[:limit]}

@app.get("/search/facets")
async def get_search_facets():
    """Get available facets for filtering"""
    categories = set()
    tags = set()
    price_range = {"min": float('inf'), "max": 0}
    rating_range = {"min": float('inf'), "max": 0}
    
    for product in search_engine.products.values():
        categories.add(product.category)
        tags.update(product.tags)
        price_range["min"] = min(price_range["min"], product.price)
        price_range["max"] = max(price_range["max"], product.price)
        rating_range["min"] = min(rating_range["min"], product.rating)
        rating_range["max"] = max(rating_range["max"], product.rating)
    
    return {
        "categories": sorted(list(categories)),
        "tags": sorted(list(tags)),
        "price_range": price_range,
        "rating_range": rating_range
    }

# Demo endpoints
@app.post("/demo/populate-products")
async def populate_demo_products():
    """Populate with demo products"""
    
    demo_products = [
        {
            "name": "Laptop Pro",
            "description": "High-performance laptop for professionals",
            "price": 1299.99,
            "category": "Electronics",
            "tags": ["computer", "portable", "professional"],
            "in_stock": True,
            "rating": 4.5
        },
        {
            "name": "Wireless Mouse",
            "description": "Ergonomic wireless mouse",
            "price": 29.99,
            "category": "Electronics",
            "tags": ["computer", "accessory", "wireless"],
            "in_stock": True,
            "rating": 4.2
        },
        {
            "name": "Coffee Maker",
            "description": "Automatic coffee maker with timer",
            "price": 89.99,
            "category": "Kitchen",
            "tags": ["coffee", "appliance", "automatic"],
            "in_stock": False,
            "rating": 3.8
        },
        {
            "name": "Running Shoes",
            "description": "Professional running shoes",
            "price": 79.99,
            "category": "Sports",
            "tags": ["shoes", "running", "fitness"],
            "in_stock": True,
            "rating": 4.7
        },
        {
            "name": "Desk Chair",
            "description": "Ergonomic office chair",
            "price": 199.99,
            "category": "Furniture",
            "tags": ["chair", "office", "ergonomic"],
            "in_stock": True,
            "rating": 4.1
        }
    ]
    
    created_products = []
    
    for product_data in demo_products:
        product = search_engine.add_product(**product_data)
        created_products.append(product)
    
    return {
        "message": f"Created {len(created_products)} demo products",
        "products": [p.dict() for p in created_products]
    }

@app.post("/demo/search-examples")
async def demonstrate_search_types():
    """Demonstrate different search types"""
    
    # Ensure we have products
    await populate_demo_products()
    
    examples = {}
    
    # Full text search
    full_text_result = search_engine.search(SearchRequest(
        query="laptop",
        search_type=SearchType.FULL_TEXT
    ))
    examples["full_text"] = {
        "query": "laptop",
        "results_count": full_text_result.total_count,
        "search_time": full_text_result.search_time
    }
    
    # Exact search
    exact_result = search_engine.search(SearchRequest(
        query="Laptop Pro",
        search_type=SearchType.EXACT
    ))
    examples["exact"] = {
        "query": "Laptop Pro",
        "results_count": exact_result.total_count,
        "search_time": exact_result.search_time
    }
    
    # Fuzzy search
    fuzzy_result = search_engine.search(SearchRequest(
        query="laptap",  # Typo
        search_type=SearchType.FUZZY
    ))
    examples["fuzzy"] = {
        "query": "laptap",
        "results_count": fuzzy_result.total_count,
        "search_time": fuzzy_result.search_time
    }
    
    # Filtered search
    filtered_result = search_engine.search(SearchRequest(
        filters=[
            Filter(field="category", operator=FilterOperator.EQUALS, value="Electronics"),
            Filter(field="price", operator=FilterOperator.LESS_THAN, value=100.0)
        ]
    ))
    examples["filtered"] = {
        "filters": ["category=Electronics", "price<100"],
        "results_count": filtered_result.total_count,
        "search_time": filtered_result.search_time
    }
    
    # Sorted search
    sorted_result = search_engine.search(SearchRequest(
        sort=[Sort(field="price", order=SortOrder.DESC)]
    ))
    examples["sorted"] = {
        "sort": "price DESC",
        "results_count": sorted_result.total_count,
        "search_time": sorted_result.search_time
    }
    
    return {
        "message": "Search type demonstrations",
        "examples": examples,
        "total_products": len(search_engine.products)
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Search & Filtering Strategies",
        "search_types": [t.value for t in SearchType],
        "filter_operators": [op.value for op in FilterOperator],
        "sort_orders": [o.value for o in SortOrder],
        "endpoints": {
            "add_product": "POST /products",
            "advanced_search": "POST /search",
            "simple_search": "GET /search/simple",
            "suggestions": "GET /search/suggestions",
            "facets": "GET /search/facets"
        },
        "demo": {
            "populate": "/demo/populate-products",
            "examples": "/demo/search-examples"
        },
        "features": [
            "Full-text search",
            "Fuzzy search",
            "Exact matching",
            "Regex search",
            "Wildcard search",
            "Advanced filtering",
            "Multi-field sorting",
            "Search suggestions",
            "Faceted search"
        ],
        "search_capabilities": {
            "text_search": "Search across name, description, category, and tags",
            "filtering": "Filter by any field with various operators",
            "sorting": "Sort by multiple fields",
            "pagination": "Limit and offset for large result sets"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
