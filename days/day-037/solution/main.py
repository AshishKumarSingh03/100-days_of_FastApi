"""
Day 037 Solution: Advanced Database Patterns & Relationships
Demonstrates complex database patterns and relationship management.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio

app = FastAPI(
    title="Advanced Database Patterns & Relationships",
    description="Complex database patterns and relationship management",
    version="1.0.0"
)

# Enums
class RelationshipType(str, Enum):
    ONE_TO_ONE = "one_to_one"
    ONE_TO_MANY = "one_to_many"
    MANY_TO_MANY = "many_to_many"
    SELF_REFERENCING = "self_referencing"
    POLYMORPHIC = "polymorphic"

class InheritanceType(str, Enum):
    SINGLE_TABLE = "single_table"
    CLASS_TABLE = "class_table"
    CONCRETE_TABLE = "concrete_table"

# Models
class User(BaseModel):
    id: int
    username: str
    email: str
    profile_id: Optional[int] = None
    created_at: datetime = Field(default_factory=datetime.now)

class UserProfile(BaseModel):
    id: int
    user_id: int
    first_name: str
    last_name: str
    bio: Optional[str] = None
    avatar_url: Optional[str] = None

class Category(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    parent_id: Optional[int] = None

class Product(BaseModel):
    id: int
    name: str
    price: float
    category_id: int
    tags: List[str] = []

class Order(BaseModel):
    id: int
    user_id: int
    total_amount: float
    status: str
    created_at: datetime = Field(default_factory=datetime.now)

class OrderItem(BaseModel):
    id: int
    order_id: int
    product_id: int
    quantity: int
    unit_price: float

class Comment(BaseModel):
    id: int
    content: str
    author_id: int
    post_id: Optional[int] = None
    parent_id: Optional[int] = None
    created_at: datetime = Field(default_factory=datetime.now)

# Advanced Pattern Models
class Content(BaseModel):
    id: int
    title: str
    content_type: str  # "article", "video", "podcast"
    content_data: Dict[str, Any]
    created_at: datetime = Field(default_factory=datetime.now)

class Tag(BaseModel):
    id: int
    name: str
    color: Optional[str] = None

class ContentTag(BaseModel):
    content_id: int
    tag_id: int
    created_at: datetime = Field(default_factory=datetime.now)

class Employee(BaseModel):
    id: int
    name: str
    email: str
    manager_id: Optional[int] = None  # Self-referencing
    department_id: int

class Department(BaseModel):
    id: int
    name: str
    parent_department_id: Optional[int] = None  # Self-referencing

# Database Pattern Manager
class DatabasePatternManager:
    def __init__(self):
        self.users = {}
        self.user_profiles = {}
        self.categories = {}
        self.products = {}
        self.orders = {}
        self.order_items = {}
        self.comments = {}
        self.contents = {}
        self.tags = {}
        self.content_tags = {}
        self.employees = {}
        self.departments = {}
        
        self.next_ids = {
            'user': 1,
            'profile': 1,
            'category': 1,
            'product': 1,
            'order': 1,
            'order_item': 1,
            'comment': 1,
            'content': 1,
            'tag': 1,
            'employee': 1,
            'department': 1
        }
    
    def _get_next_id(self, entity_type: str) -> int:
        """Get next ID for entity type"""
        next_id = self.next_ids[entity_type]
        self.next_ids[entity_type] += 1
        return next_id
    
    # One-to-One Relationship
    def create_user_with_profile(self, username: str, email: str, 
                               first_name: str, last_name: str) -> tuple[User, UserProfile]:
        """Create user with one-to-one profile relationship"""
        user_id = self._get_next_id('user')
        profile_id = self._get_next_id('profile')
        
        user = User(
            id=user_id,
            username=username,
            email=email,
            profile_id=profile_id
        )
        
        profile = UserProfile(
            id=profile_id,
            user_id=user_id,
            first_name=first_name,
            last_name=last_name
        )
        
        self.users[user_id] = user
        self.user_profiles[profile_id] = profile
        
        return user, profile
    
    def get_user_with_profile(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Get user with their profile"""
        user = self.users.get(user_id)
        if not user:
            return None
        
        profile = self.user_profiles.get(user.profile_id) if user.profile_id else None
        
        return {
            "user": user.dict(),
            "profile": profile.dict() if profile else None
        }
    
    # One-to-Many Relationship
    def create_category_with_products(self, name: str, description: str = None,
                                    parent_id: int = None) -> Category:
        """Create category that can have many products"""
        category_id = self._get_next_id('category')
        
        category = Category(
            id=category_id,
            name=name,
            description=description,
            parent_id=parent_id
        )
        
        self.categories[category_id] = category
        return category
    
    def add_product_to_category(self, category_id: int, name: str, 
                               price: float, tags: List[str] = None) -> Product:
        """Add product to category (one-to-many)"""
        category = self.categories.get(category_id)
        if not category:
            raise ValueError("Category not found")
        
        product_id = self._get_next_id('product')
        
        product = Product(
            id=product_id,
            name=name,
            price=price,
            category_id=category_id,
            tags=tags or []
        )
        
        self.products[product_id] = product
        return product
    
    def get_category_with_products(self, category_id: int) -> Optional[Dict[str, Any]]:
        """Get category with all its products"""
        category = self.categories.get(category_id)
        if not category:
            return None
        
        products = [p for p in self.products.values() if p.category_id == category_id]
        
        return {
            "category": category.dict(),
            "products": [p.dict() for p in products]
        }
    
    # Many-to-Many Relationship
    def create_order_with_items(self, user_id: int, items: List[Dict[str, Any]]) -> Order:
        """Create order with multiple items (many-to-many through order_items)"""
        order_id = self._get_next_id('order')
        
        # Calculate total
        total_amount = sum(item['quantity'] * item['unit_price'] for item in items)
        
        order = Order(
            id=order_id,
            user_id=user_id,
            total_amount=total_amount,
            status="pending"
        )
        
        self.orders[order_id] = order
        
        # Create order items
        for item_data in items:
            item_id = self._get_next_id('order_item')
            
            order_item = OrderItem(
                id=item_id,
                order_id=order_id,
                product_id=item_data['product_id'],
                quantity=item_data['quantity'],
                unit_price=item_data['unit_price']
            )
            
            self.order_items[item_id] = order_item
        
        return order
    
    def get_order_with_items(self, order_id: int) -> Optional[Dict[str, Any]]:
        """Get order with all its items"""
        order = self.orders.get(order_id)
        if not order:
            return None
        
        items = [i for i in self.order_items.values() if i.order_id == order_id]
        
        return {
            "order": order.dict(),
            "items": [i.dict() for i in items]
        }
    
    # Self-Referencing Relationship
    def create_comment_with_replies(self, content: str, author_id: int,
                                   post_id: int = None, parent_id: int = None) -> Comment:
        """Create comment with optional parent (self-referencing)"""
        comment_id = self._get_next_id('comment')
        
        comment = Comment(
            id=comment_id,
            content=content,
            author_id=author_id,
            post_id=post_id,
            parent_id=parent_id
        )
        
        self.comments[comment_id] = comment
        return comment
    
    def get_comment_thread(self, comment_id: int) -> Optional[Dict[str, Any]]:
        """Get comment with all replies (thread)"""
        comment = self.comments.get(comment_id)
        if not comment:
            return None
        
        # Get all replies
        replies = [c for c in self.comments.values() if c.parent_id == comment_id]
        
        # Recursively get nested replies
        def get_nested_replies(parent_id: int) -> List[Dict]:
            nested_replies = []
            for reply in self.comments.values():
                if reply.parent_id == parent_id:
                    reply_data = reply.dict()
                    reply_data['replies'] = get_nested_replies(reply.id)
                    nested_replies.append(reply_data)
            return nested_replies
        
        comment_data = comment.dict()
        comment_data['replies'] = get_nested_replies(comment_id)
        
        return comment_data
    
    # Polymorphic Relationship
    def create_content_with_tags(self, title: str, content_type: str,
                                content_data: Dict[str, Any], tag_names: List[str]) -> Content:
        """Create content with polymorphic tagging"""
        content_id = self._get_next_id('content')
        
        content = Content(
            id=content_id,
            title=title,
            content_type=content_type,
            content_data=content_data
        )
        
        self.contents[content_id] = content
        
        # Create tags if they don't exist
        tag_ids = []
        for tag_name in tag_names:
            tag = self._get_or_create_tag(tag_name)
            tag_ids.append(tag.id)
            
            # Create content-tag relationship
            content_tag_id = len(self.content_tags) + 1
            content_tag = ContentTag(
                content_id=content_id,
                tag_id=tag.id
            )
            self.content_tags[content_tag_id] = content_tag
        
        return content
    
    def _get_or_create_tag(self, name: str) -> Tag:
        """Get existing tag or create new one"""
        for tag in self.tags.values():
            if tag.name == name:
                return tag
        
        tag_id = self._get_next_id('tag')
        tag = Tag(id=tag_id, name=name)
        self.tags[tag_id] = tag
        return tag
    
    def get_content_with_tags(self, content_id: int) -> Optional[Dict[str, Any]]:
        """Get content with all its tags"""
        content = self.contents.get(content_id)
        if not content:
            return None
        
        # Get tags for this content
        tag_ids = [ct.tag_id for ct in self.content_tags.values() if ct.content_id == content_id]
        tags = [self.tags[tid] for tid in tag_ids if tid in self.tags]
        
        return {
            "content": content.dict(),
            "tags": [t.dict() for t in tags]
        }
    
    # Hierarchical Data (Self-Referencing)
    def create_employee_hierarchy(self, name: str, email: str, 
                                 manager_id: int = None, department_id: int = None) -> Employee:
        """Create employee in hierarchical structure"""
        employee_id = self._get_next_id('employee')
        
        employee = Employee(
            id=employee_id,
            name=name,
            email=email,
            manager_id=manager_id,
            department_id=department_id or 1
        )
        
        self.employees[employee_id] = employee
        return employee
    
    def get_employee_hierarchy(self, employee_id: int) -> Optional[Dict[str, Any]]:
        """Get employee with manager and subordinates"""
        employee = self.employees.get(employee_id)
        if not employee:
            return None
        
        # Get manager
        manager = self.employees.get(employee.manager_id) if employee.manager_id else None
        
        # Get subordinates
        subordinates = [e for e in self.employees.values() if e.manager_id == employee_id]
        
        return {
            "employee": employee.dict(),
            "manager": manager.dict() if manager else None,
            "subordinates": [s.dict() for s in subordinates]
        }

# Initialize pattern manager
pattern_manager = DatabasePatternManager()

# API Endpoints
@app.post("/patterns/one-to-one/user")
async def create_user_with_profile(username: str, email: str, first_name: str, last_name: str):
    """Create user with one-to-one profile relationship"""
    user, profile = pattern_manager.create_user_with_profile(username, email, first_name, last_name)
    return {"user": user.dict(), "profile": profile.dict()}

@app.get("/patterns/one-to-one/user/{user_id}")
async def get_user_with_profile(user_id: int):
    """Get user with profile"""
    result = pattern_manager.get_user_with_profile(user_id)
    if not result:
        raise HTTPException(status_code=404, detail="User not found")
    return result

@app.post("/patterns/one-to-many/category")
async def create_category(name: str, description: str = None, parent_id: int = None):
    """Create category for one-to-many relationship"""
    category = pattern_manager.create_category_with_products(name, description, parent_id)
    return category.dict()

@app.post("/patterns/one-to-many/category/{category_id}/product")
async def add_product_to_category(category_id: int, name: str, price: float, tags: List[str] = None):
    """Add product to category"""
    product = pattern_manager.add_product_to_category(category_id, name, price, tags)
    return product.dict()

@app.get("/patterns/one-to-many/category/{category_id}")
async def get_category_with_products(category_id: int):
    """Get category with products"""
    result = pattern_manager.get_category_with_products(category_id)
    if not result:
        raise HTTPException(status_code=404, detail="Category not found")
    return result

@app.post("/patterns/many-to-many/order")
async def create_order_with_items(user_id: int, items: List[Dict[str, Any]]):
    """Create order with items (many-to-many)"""
    order = pattern_manager.create_order_with_items(user_id, items)
    return order.dict()

@app.get("/patterns/many-to-many/order/{order_id}")
async def get_order_with_items(order_id: int):
    """Get order with items"""
    result = pattern_manager.get_order_with_items(order_id)
    if not result:
        raise HTTPException(status_code=404, detail="Order not found")
    return result

@app.post("/patterns/self-referencing/comment")
async def create_comment(content: str, author_id: int, post_id: int = None, parent_id: int = None):
    """Create comment with optional parent"""
    comment = pattern_manager.create_comment_with_replies(content, author_id, post_id, parent_id)
    return comment.dict()

@app.get("/patterns/self-referencing/comment/{comment_id}/thread")
async def get_comment_thread(comment_id: int):
    """Get comment thread with replies"""
    result = pattern_manager.get_comment_thread(comment_id)
    if not result:
        raise HTTPException(status_code=404, detail="Comment not found")
    return result

@app.post("/patterns/polymorphic/content")
async def create_content_with_tags(title: str, content_type: str, content_data: Dict[str, Any], tag_names: List[str]):
    """Create content with polymorphic tagging"""
    content = pattern_manager.create_content_with_tags(title, content_type, content_data, tag_names)
    return content.dict()

@app.get("/patterns/polymorphic/content/{content_id}")
async def get_content_with_tags(content_id: int):
    """Get content with tags"""
    result = pattern_manager.get_content_with_tags(content_id)
    if not result:
        raise HTTPException(status_code=404, detail="Content not found")
    return result

@app.post("/patterns/hierarchical/employee")
async def create_employee(name: str, email: str, manager_id: int = None, department_id: int = None):
    """Create employee in hierarchy"""
    employee = pattern_manager.create_employee_hierarchy(name, email, manager_id, department_id)
    return employee.dict()

@app.get("/patterns/hierarchical/employee/{employee_id}")
async def get_employee_hierarchy(employee_id: int):
    """Get employee hierarchy"""
    result = pattern_manager.get_employee_hierarchy(employee_id)
    if not result:
        raise HTTPException(status_code=404, detail="Employee not found")
    return result

# Demo endpoints
@app.post("/demo/setup-all-patterns")
async def setup_all_patterns():
    """Setup examples of all relationship patterns"""
    
    results = {}
    
    # One-to-One
    user, profile = pattern_manager.create_user_with_profile("john_doe", "john@example.com", "John", "Doe")
    results["one_to_one"] = {"user": user.dict(), "profile": profile.dict()}
    
    # One-to-Many
    category = pattern_manager.create_category_with_products("Electronics", "Electronic devices")
    product1 = pattern_manager.add_product_to_category(category.id, "Laptop", 999.99, ["computer", "portable"])
    product2 = pattern_manager.add_product_to_category(category.id, "Mouse", 29.99, ["computer", "accessory"])
    results["one_to_many"] = {"category": category.dict(), "products": [product1.dict(), product2.dict()]}
    
    # Many-to-Many
    order_items = [
        {"product_id": product1.id, "quantity": 1, "unit_price": 999.99},
        {"product_id": product2.id, "quantity": 2, "unit_price": 29.99}
    ]
    order = pattern_manager.create_order_with_items(user.id, order_items)
    results["many_to_many"] = {"order": order.dict(), "items_count": len(order_items)}
    
    # Self-Referencing
    comment1 = pattern_manager.create_comment_with_replies("Great post!", user.id, 1)
    comment2 = pattern_manager.create_comment_with_replies("Thanks for sharing!", user.id, 1, comment1.id)
    results["self_referencing"] = {"comments": [comment1.dict(), comment2.dict()]}
    
    # Polymorphic
    content = pattern_manager.create_content_with_tags(
        "FastAPI Tutorial", 
        "article",
        {"content": "Learn FastAPI...", "word_count": 1500},
        ["python", "web", "api"]
    )
    results["polymorphic"] = {"content": content.dict()}
    
    # Hierarchical
    manager = pattern_manager.create_employee_hierarchy("Jane Smith", "jane@example.com")
    employee = pattern_manager.create_employee_hierarchy("Bob Johnson", "bob@example.com", manager.id)
    results["hierarchical"] = {"manager": manager.dict(), "employee": employee.dict()}
    
    return {
        "message": "All relationship patterns setup completed",
        "results": results,
        "pattern_count": len(results)
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced Database Patterns & Relationships",
        "relationship_types": [t.value for t in RelationshipType],
        "inheritance_types": [t.value for t in InheritanceType],
        "endpoints": {
            "one_to_one": {
                "create": "/patterns/one-to-one/user",
                "get": "/patterns/one-to-one/user/{user_id}"
            },
            "one_to_many": {
                "create_category": "/patterns/one-to-many/category",
                "add_product": "/patterns/one-to-many/category/{category_id}/product",
                "get_category": "/patterns/one-to-many/category/{category_id}"
            },
            "many_to_many": {
                "create_order": "/patterns/many-to-many/order",
                "get_order": "/patterns/many-to-many/order/{order_id}"
            },
            "self_referencing": {
                "create_comment": "/patterns/self-referencing/comment",
                "get_thread": "/patterns/self-referencing/comment/{comment_id}/thread"
            },
            "polymorphic": {
                "create_content": "/patterns/polymorphic/content",
                "get_content": "/patterns/polymorphic/content/{content_id}"
            },
            "hierarchical": {
                "create_employee": "/patterns/hierarchical/employee",
                "get_hierarchy": "/patterns/hierarchical/employee/{employee_id}"
            }
        },
        "demo": "/demo/setup-all-patterns",
        "features": [
            "One-to-One relationships",
            "One-to-Many relationships", 
            "Many-to-Many relationships",
            "Self-referencing relationships",
            "Polymorphic relationships",
            "Hierarchical data structures"
        ],
        "patterns_explained": {
            "one_to_one": "Each user has exactly one profile",
            "one_to_many": "Category can have many products",
            "many_to_many": "Orders can have many products, products can be in many orders",
            "self_referencing": "Comments can reply to other comments",
            "polymorphic": "Content can be tagged with multiple tags",
            "hierarchical": "Employees can manage other employees"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
