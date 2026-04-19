"""
Example 2: Document Modeling Patterns
Demonstrates different MongoDB document modeling approaches.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from bson import ObjectId
from enum import Enum

app = FastAPI(title="Document Modeling Patterns")

# Enums
class OrderStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

class PaymentMethod(str, Enum):
    CREDIT_CARD = "credit_card"
    PAYPAL = "paypal"
    BANK_TRANSFER = "bank_transfer"

# Models
class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate
    
    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)

# Pattern 1: Embedding (One-to-One/One-to-Few)
class Customer(BaseModel):
    id: PyObjectId
    name: str
    email: str
    phone: str
    address: Dict[str, str]  # Embedded address
    preferences: Dict[str, Any]  # Embedded preferences
    created_at: datetime

class CustomerCreate(BaseModel):
    name: str
    email: str
    phone: str
    address: Dict[str, str]
    preferences: Dict[str, Any] = {}

# Pattern 2: Referencing (One-to-Many)
class Product(BaseModel):
    id: PyObjectId
    name: str
    price: float
    category: str
    description: str
    in_stock: int
    created_at: datetime

class ProductCreate(BaseModel):
    name: str
    price: float
    category: str
    description: str
    in_stock: int = 0

class Order(BaseModel):
    id: PyObjectId
    customer_id: PyObjectId  # Reference to customer
    items: List[Dict[str, Any]]  # Embedded order items
    total_amount: float
    status: OrderStatus
    payment_method: PaymentMethod
    shipping_address: Dict[str, str]
    created_at: datetime
    updated_at: datetime

class OrderCreate(BaseModel):
    customer_id: PyObjectId
    items: List[Dict[str, Any]]
    payment_method: PaymentMethod
    shipping_address: Dict[str, str]

# Pattern 3: Hybrid (Mixed Embedding and Referencing)
class BlogPost(BaseModel):
    id: PyObjectId
    title: str
    content: str
    author_id: PyObjectId  # Reference to author
    tags: List[str]  # Embedded tags
    metadata: Dict[str, Any]  # Embedded metadata
    comment_count: int
    view_count: int
    created_at: datetime
    updated_at: datetime

class BlogPostCreate(BaseModel):
    title: str
    content: str
    author_id: PyObjectId
    tags: List[str] = []
    metadata: Dict[str, Any] = {}

class Comment(BaseModel):
    id: PyObjectId
    post_id: PyObjectId  # Reference to post
    author_id: PyObjectId  # Reference to author
    content: str
    parent_id: Optional[PyObjectId] = None  # For nested comments
    created_at: datetime

class CommentCreate(BaseModel):
    content: str
    parent_id: Optional[PyObjectId] = None

# Mock MongoDB collections
class MockCollectionManager:
    def __init__(self):
        self.collections = {
            "customers": {},
            "products": {},
            "orders": {},
            "blog_posts": {},
            "comments": {}
        }
    
    def get_collection(self, name: str):
        return MockCollection(self.collections[name])

class MockCollection:
    def __init__(self, data: Dict[str, Any]):
        self.data = data
    
    async def insert_one(self, document: Dict[str, Any]) -> MockInsertOneResult:
        doc_id = ObjectId()
        document["_id"] = doc_id
        document["created_at"] = datetime.now()
        document["updated_at"] = datetime.now()
        self.data[str(doc_id)] = document
        return MockInsertOneResult(doc_id)
    
    async def find_one(self, filter_dict: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        for doc in self.data.values():
            if self._matches(doc, filter_dict):
                return doc
        return None
    
    async def find(self, filter_dict: Dict[str, Any] = None) -> MockCursor:
        if filter_dict is None:
            filter_dict = {}
        
        docs = []
        for doc in self.data.values():
            if self._matches(doc, filter_dict):
                docs.append(doc)
        
        return MockCursor(docs)
    
    async def update_one(self, filter_dict: Dict[str, Any], update_dict: Dict[str, Any]) -> MockUpdateResult:
        updated = 0
        for doc in self.data.values():
            if self._matches(doc, filter_dict):
                if "$set" in update_dict:
                    doc.update(update_dict["$set"])
                if "$inc" in update_dict:
                    for key, value in update_dict["$inc"].items():
                        doc[key] = doc.get(key, 0) + value
                doc["updated_at"] = datetime.now()
                updated += 1
                break
        return MockUpdateResult(updated)
    
    async def delete_one(self, filter_dict: Dict[str, Any]) -> MockDeleteResult:
        doc_id_to_delete = None
        for doc_id, doc in self.data.items():
            if self._matches(doc, filter_dict):
                doc_id_to_delete = doc_id
                break
        
        if doc_id_to_delete:
            del self.data[doc_id_to_delete]
            return MockDeleteResult(1)
        
        return MockDeleteResult(0)
    
    def _matches(self, doc: Dict[str, Any], filter_dict: Dict[str, Any]) -> bool:
        for key, value in filter_dict.items():
            if key not in doc:
                return False
            
            if isinstance(value, dict) and "$in" in value:
                if doc[key] not in value["$in"]:
                    return False
            elif doc[key] != value:
                return False
        
        return True

class MockCursor:
    def __init__(self, documents: List[Dict[str, Any]]):
        self.documents = documents
    
    async def to_list(self, length: int = None):
        if length:
            return self.documents[:length]
        return self.documents

class MockInsertOneResult:
    def __init__(self, inserted_id: ObjectId):
        self.inserted_id = inserted_id

class MockUpdateResult:
    def __init__(self, modified_count: int):
        self.modified_count = modified_count

class MockDeleteResult:
    def __init__(self, deleted_count: int):
        self.deleted_count = deleted_count

# Initialize collections
collection_manager = MockCollectionManager()
customers = collection_manager.get_collection("customers")
products = collection_manager.get_collection("products")
orders = collection_manager.get_collection("orders")
blog_posts = collection_manager.get_collection("blog_posts")
comments = collection_manager.get_collection("comments")

# Pattern 1: Embedding endpoints
@app.post("/customers/", response_model=Customer, status_code=201)
async def create_customer(customer_data: CustomerCreate):
    """Create customer with embedded address and preferences"""
    # Check if email exists
    existing = await customers.find_one({"email": customer_data.email})
    if existing:
        raise HTTPException(status_code=400, detail="Email already exists")
    
    # Insert customer
    result = await customers.insert_one(customer_data.dict())
    
    # Get created customer
    created_customer = await customers.find_one({"_id": result.inserted_id})
    
    return Customer(
        id=created_customer["_id"],
        name=created_customer["name"],
        email=created_customer["email"],
        phone=created_customer["phone"],
        address=created_customer["address"],
        preferences=created_customer["preferences"],
        created_at=created_customer["created_at"]
    )

@app.get("/customers/{customer_id}", response_model=Customer)
async def get_customer(customer_id: PyObjectId):
    """Get customer with embedded data"""
    customer = await customers.find_one({"_id": customer_id})
    
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    return Customer(
        id=customer["_id"],
        name=customer["name"],
        email=customer["email"],
        phone=customer["phone"],
        address=customer["address"],
        preferences=customer["preferences"],
        created_at=customer["created_at"]
    )

# Pattern 2: Referencing endpoints
@app.post("/products/", response_model=Product, status_code=201)
async def create_product(product_data: ProductCreate):
    """Create product"""
    result = await products.insert_one(product_data.dict())
    
    created_product = await products.find_one({"_id": result.inserted_id})
    
    return Product(
        id=created_product["_id"],
        name=created_product["name"],
        price=created_product["price"],
        category=created_product["category"],
        description=created_product["description"],
        in_stock=created_product["in_stock"],
        created_at=created_product["created_at"]
    )

@app.post("/orders/", response_model=Order, status_code=201)
async def create_order(order_data: OrderCreate):
    """Create order with customer reference and embedded items"""
    # Check if customer exists
    customer = await customers.find_one({"_id": order_data.customer_id})
    if not customer:
        raise HTTPException(status_code=400, detail="Customer not found")
    
    # Calculate total amount
    total_amount = sum(item["price"] * item["quantity"] for item in order_data.items)
    
    # Create order document
    order_dict = order_data.dict()
    order_dict["total_amount"] = total_amount
    order_dict["status"] = OrderStatus.PENDING.value
    
    result = await orders.insert_one(order_dict)
    
    # Get created order
    created_order = await orders.find_one({"_id": result.inserted_id})
    
    return Order(
        id=created_order["_id"],
        customer_id=created_order["customer_id"],
        items=created_order["items"],
        total_amount=created_order["total_amount"],
        status=OrderStatus(created_order["status"]),
        payment_method=PaymentMethod(created_order["payment_method"]),
        shipping_address=created_order["shipping_address"],
        created_at=created_order["created_at"],
        updated_at=created_order["updated_at"]
    )

@app.get("/orders/{order_id}", response_model=Order)
async def get_order(order_id: PyObjectId):
    """Get order with customer reference"""
    order = await orders.find_one({"_id": order_id})
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    return Order(
        id=order["_id"],
        customer_id=order["customer_id"],
        items=order["items"],
        total_amount=order["total_amount"],
        status=OrderStatus(order["status"]),
        payment_method=PaymentMethod(order["payment_method"]),
        shipping_address=order["shipping_address"],
        created_at=order["created_at"],
        updated_at=order["updated_at"]
    )

@app.get("/orders/customer/{customer_id}", response_model=List[Order])
async def get_customer_orders(customer_id: PyObjectId):
    """Get all orders for a customer"""
    order_docs = await orders.find({"customer_id": customer_id}).to_list()
    
    return [
        Order(
            id=order["_id"],
            customer_id=order["customer_id"],
            items=order["items"],
            total_amount=order["total_amount"],
            status=OrderStatus(order["status"]),
            payment_method=PaymentMethod(order["payment_method"]),
            shipping_address=order["shipping_address"],
            created_at=order["created_at"],
            updated_at=order["updated_at"]
        )
        for order in order_docs
    ]

# Pattern 3: Hybrid endpoints
@app.post("/blog-posts/", response_model=BlogPost, status_code=201)
async def create_blog_post(post_data: BlogPostCreate):
    """Create blog post with author reference and embedded tags"""
    # Check if author exists
    customer = await customers.find_one({"_id": post_data.author_id})
    if not customer:
        raise HTTPException(status_code=400, detail="Author not found")
    
    # Create blog post
    post_dict = post_data.dict()
    post_dict["comment_count"] = 0
    post_dict["view_count"] = 0
    
    result = await blog_posts.insert_one(post_dict)
    
    # Get created post
    created_post = await blog_posts.find_one({"_id": result.inserted_id})
    
    return BlogPost(
        id=created_post["_id"],
        title=created_post["title"],
        content=created_post["content"],
        author_id=created_post["author_id"],
        tags=created_post["tags"],
        metadata=created_post["metadata"],
        comment_count=created_post["comment_count"],
        view_count=created_post["view_count"],
        created_at=created_post["created_at"],
        updated_at=created_post["updated_at"]
    )

@app.post("/blog-posts/{post_id}/comments", response_model=Comment, status_code=201)
async def create_comment(post_id: PyObjectId, comment_data: CommentCreate, author_id: PyObjectId):
    """Create comment with post and author references"""
    # Check if post exists
    post = await blog_posts.find_one({"_id": post_id})
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    # Check if author exists
    customer = await customers.find_one({"_id": author_id})
    if not customer:
        raise HTTPException(status_code=400, detail="Author not found")
    
    # Create comment
    comment_dict = comment_data.dict()
    comment_dict["post_id"] = post_id
    comment_dict["author_id"] = author_id
    
    result = await comments.insert_one(comment_dict)
    
    # Update post comment count
    await blog_posts.update_one(
        {"_id": post_id},
        {"$inc": {"comment_count": 1}}
    )
    
    # Get created comment
    created_comment = await comments.find_one({"_id": result.inserted_id})
    
    return Comment(
        id=created_comment["_id"],
        post_id=created_comment["post_id"],
        author_id=created_comment["author_id"],
        content=created_comment["content"],
        parent_id=created_comment.get("parent_id"),
        created_at=created_comment["created_at"]
    )

@app.get("/blog-posts/{post_id}/comments", response_model=List[Comment])
async def get_post_comments(post_id: PyObjectId):
    """Get all comments for a post"""
    comment_docs = await comments.find({"post_id": post_id}).to_list()
    
    return [
        Comment(
            id=comment["_id"],
            post_id=comment["post_id"],
            author_id=comment["author_id"],
            content=comment["content"],
            parent_id=comment.get("parent_id"),
            created_at=comment["created_at"]
        )
        for comment in comment_docs
    ]

# Demo endpoints
@app.post("/demo/create-sample-data")
async def create_sample_data():
    """Create sample data demonstrating all patterns"""
    
    # Pattern 1: Create customer with embedded data
    customer_data = CustomerCreate(
        name="Alice Johnson",
        email="alice@example.com",
        phone="+1234567890",
        address={
            "street": "123 Main St",
            "city": "New York",
            "state": "NY",
            "zip": "10001"
        },
        preferences={
            "theme": "dark",
            "notifications": True,
            "language": "en"
        }
    )
    
    customer = await create_customer(customer_data)
    
    # Pattern 2: Create products and order
    product1 = await create_product(ProductCreate(
        name="Laptop",
        price=999.99,
        category="Electronics",
        description="High-performance laptop",
        in_stock=10
    ))
    
    product2 = await create_product(ProductCreate(
        name="Mouse",
        price=29.99,
        category="Electronics",
        description="Wireless mouse",
        in_stock=50
    ))
    
    order = await create_order(OrderCreate(
        customer_id=customer.id,
        items=[
            {"product_id": product1.id, "name": "Laptop", "price": 999.99, "quantity": 1},
            {"product_id": product2.id, "name": "Mouse", "price": 29.99, "quantity": 2}
        ],
        payment_method=PaymentMethod.CREDIT_CARD,
        shipping_address=customer_data.address
    ))
    
    # Pattern 3: Create blog post and comments
    post = await create_blog_post(BlogPostCreate(
        title="Understanding MongoDB Document Modeling",
        content="Document modeling is a crucial aspect of MongoDB design...",
        author_id=customer.id,
        tags=["mongodb", "database", "modeling"],
        metadata={"word_count": 1500, "reading_time": 5}
    ))
    
    comment1 = await create_comment(post.id, CommentCreate(content="Great article!"), customer.id)
    comment2 = await create_comment(post.id, CommentCreate(content="Very helpful, thanks!"), customer.id)
    
    return {
        "message": "Sample data created for all patterns",
        "patterns": {
            "embedding": {
                "customer_id": str(customer.id),
                "embedded_fields": ["address", "preferences"]
            },
            "referencing": {
                "order_id": str(order.id),
                "customer_reference": str(order.customer_id),
                "embedded_items": len(order.items)
            },
            "hybrid": {
                "post_id": str(post.id),
                "author_reference": str(post.author_id),
                "embedded_tags": post.tags,
                "comment_references": 2
            }
        }
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Document Modeling Patterns",
        "patterns": {
            "embedding": "Embed related data (1:1, 1:few)",
            "referencing": "Use references for 1:many",
            "hybrid": "Mix of embedding and referencing"
        },
        "endpoints": {
            "embedding": {
                "create_customer": "/customers/",
                "get_customer": "/customers/{customer_id}"
            },
            "referencing": {
                "create_product": "/products/",
                "create_order": "/orders/",
                "get_order": "/orders/{order_id}",
                "customer_orders": "/orders/customer/{customer_id}"
            },
            "hybrid": {
                "create_post": "/blog-posts/",
                "create_comment": "/blog-posts/{post_id}/comments",
                "post_comments": "/blog-posts/{post_id}/comments"
            }
        },
        "demo": "/demo/create-sample-data",
        "modeling_considerations": [
            "Data access patterns",
            "Document size limits (16MB)",
            "Query performance",
            "Data consistency",
            "Update frequency"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
