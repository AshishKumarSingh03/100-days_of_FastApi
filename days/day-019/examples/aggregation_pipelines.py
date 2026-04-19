"""
Example 3: MongoDB Aggregation Pipelines
Demonstrates MongoDB aggregation framework for data analysis.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from bson import ObjectId
from enum import Enum

app = FastAPI(title="MongoDB Aggregation Pipelines")

# Enums
class OrderStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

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

class SalesReport(BaseModel):
    period: str
    total_sales: float
    total_orders: int
    average_order_value: float
    top_products: List[Dict[str, Any]]

class CustomerAnalytics(BaseModel):
    customer_id: PyObjectId
    total_orders: int
    total_spent: float
    average_order_value: float
    favorite_category: str
    last_order_date: datetime

class ProductAnalytics(BaseModel):
    product_id: PyObjectId
    product_name: str
    total_sold: int
    total_revenue: float
    average_rating: float
    sales_trend: str

# Mock MongoDB with aggregation support
class MockAggregationCollection:
    def __init__(self, data: Dict[str, Any]):
        self.data = data
    
    async def insert_one(self, document: Dict[str, Any]) -> MockInsertOneResult:
        doc_id = ObjectId()
        document["_id"] = doc_id
        document["created_at"] = datetime.now()
        self.data[str(doc_id)] = document
        return MockInsertOneResult(doc_id)
    
    async def aggregate(self, pipeline: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Mock aggregation pipeline execution"""
        results = []
        
        # Match stage
        if pipeline and pipeline[0].get("$match"):
            match_filter = pipeline[0]["$match"]
            filtered_docs = []
            for doc in self.data.values():
                if self._matches(doc, match_filter):
                    filtered_docs.append(doc)
        else:
            filtered_docs = list(self.data.values())
        
        # Group stage
        group_stage = next((stage for stage in pipeline if "$group" in stage), None)
        if group_stage:
            group_config = group_stage["$group"]
            grouped_results = {}
            
            for doc in filtered_docs:
                # Determine group key
                if "_id" in group_config:
                    if isinstance(group_config["_id"], dict):
                        # Group by field
                        group_field = list(group_config["_id"].keys())[0]
                        group_key = doc.get(group_field, "unknown")
                    else:
                        # Group by specific value
                        group_key = group_config["_id"]
                else:
                    group_key = "all"
                
                if group_key not in grouped_results:
                    grouped_results[group_key] = {
                        "_id": group_key,
                        "count": 0,
                        "total": 0,
                        "docs": []
                    }
                
                grouped_results[group_key]["count"] += 1
                grouped_results[group_key]["total"] += doc.get("amount", doc.get("price", 0))
                grouped_results[group_key]["docs"].append(doc)
            
            # Apply aggregation operations
            for group_key, group_data in grouped_results.items():
                for key, operation in group_config.items():
                    if key == "_id":
                        continue
                    
                    if operation == {"$sum": "$amount"}:
                        group_data[key] = sum(doc.get("amount", 0) for doc in group_data["docs"])
                    elif operation == {"$avg": "$amount"}:
                        amounts = [doc.get("amount", 0) for doc in group_data["docs"]]
                        group_data[key] = sum(amounts) / len(amounts) if amounts else 0
                    elif operation == {"$max": "$amount"}:
                        group_data[key] = max(doc.get("amount", 0) for doc in group_data["docs"])
                    elif operation == {"$min": "$amount"}:
                        group_data[key] = min(doc.get("amount", 0) for doc in group_data["docs"])
            
            results = list(grouped_results.values())
        
        # Sort stage
        sort_stage = next((stage for stage in pipeline if "$sort" in stage), None)
        if sort_stage and results:
            sort_field = list(sort_stage["$sort"].keys())[0]
            sort_direction = sort_stage["$sort"][sort_field]
            results.sort(key=lambda x: x.get(sort_field, 0), reverse=sort_direction == -1)
        
        # Limit stage
        limit_stage = next((stage for stage in pipeline if "$limit" in stage), None)
        if limit_stage and results:
            results = results[:limit_stage["$limit"]]
        
        # Project stage
        project_stage = next((stage for stage in pipeline if "$project" in stage), None)
        if project_stage and results:
            project_config = project_stage["$project"]
            projected_results = []
            
            for result in results:
                projected_result = {}
                for key, value in project_config.items():
                    if isinstance(value, str) and value.startswith("$"):
                        field_name = value[1:]
                        projected_result[key] = result.get(field_name)
                    else:
                        projected_result[key] = value
                
                projected_results.append(projected_result)
            
            results = projected_results
        
        return results
    
    def _matches(self, doc: Dict[str, Any], filter_dict: Dict[str, Any]) -> bool:
        """Check if document matches filter"""
        for key, value in filter_dict.items():
            if key not in doc:
                return False
            
            if isinstance(value, dict):
                if "$gte" in value:
                    if doc[key] < value["$gte"]:
                        return False
                elif "$lte" in value:
                    if doc[key] > value["$lte"]:
                        return False
                elif "$in" in value:
                    if doc[key] not in value["$in"]:
                        return False
            elif doc[key] != value:
                return False
        
        return True

class MockInsertOneResult:
    def __init__(self, inserted_id: ObjectId):
        self.inserted_id = inserted_id

# Initialize collections with sample data
orders_data = {}
customers_data = {}
products_data = {}

orders_collection = MockAggregationCollection(orders_data)
customers_collection = MockAggregationCollection(customers_data)
products_collection = MockAggregationCollection(products_data)

# Aggregation endpoints
@app.get("/analytics/sales/summary")
async def get_sales_summary(
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None
):
    """Get sales summary with aggregation"""
    
    # Build match stage
    match_stage = {}
    if start_date or end_date:
        date_filter = {}
        if start_date:
            date_filter["$gte"] = start_date
        if end_date:
            date_filter["$lte"] = end_date
        match_stage["created_at"] = date_filter
    
    # Build aggregation pipeline
    pipeline = []
    
    if match_stage:
        pipeline.append({"$match": match_stage})
    
    pipeline.extend([
        {
            "$group": {
                "_id": None,
                "total_sales": {"$sum": "$total_amount"},
                "total_orders": {"$sum": 1},
                "average_order_value": {"$avg": "$total_amount"}
            }
        },
        {
            "$project": {
                "_id": 0,
                "total_sales": 1,
                "total_orders": 1,
                "average_order_value": 1
            }
        }
    ])
    
    results = await orders_collection.aggregate(pipeline)
    
    if results:
        return SalesReport(
            period=f"{start_date or 'all'} to {end_date or 'present'}",
            total_sales=results[0]["total_sales"],
            total_orders=results[0]["total_orders"],
            average_order_value=results[0]["average_order_value"],
            top_products=[]
        )
    
    return SalesReport(
        period="No data",
        total_sales=0.0,
        total_orders=0,
        average_order_value=0.0,
        top_products=[]
    )

@app.get("/analytics/sales/by-category")
async def get_sales_by_category():
    """Get sales breakdown by category"""
    
    pipeline = [
        {
            "$unwind": "$items"
        },
        {
            "$group": {
                "_id": "$items.category",
                "total_sales": {"$sum": {"$multiply": ["$items.price", "$items.quantity"]}},
                "total_quantity": {"$sum": "$items.quantity"},
                "order_count": {"$sum": 1}
            }
        },
        {
            "$sort": {"total_sales": -1}
        },
        {
            "$project": {
                "category": "$_id",
                "total_sales": 1,
                "total_quantity": 1,
                "order_count": 1,
                "_id": 0
            }
        }
    ]
    
    results = await orders_collection.aggregate(pipeline)
    return {"categories": results}

@app.get("/analytics/customers/top-spenders")
async def get_top_spenders(limit: int = 10):
    """Get top customers by total spending"""
    
    pipeline = [
        {
            "$group": {
                "_id": "$customer_id",
                "total_spent": {"$sum": "$total_amount"},
                "order_count": {"$sum": 1},
                "average_order_value": {"$avg": "$total_amount"},
                "last_order": {"$max": "$created_at"}
            }
        },
        {
            "$sort": {"total_spent": -1}
        },
        {
            "$limit": limit
        },
        {
            "$project": {
                "customer_id": "$_id",
                "total_spent": 1,
                "order_count": 1,
                "average_order_value": 1,
                "last_order": 1,
                "_id": 0
            }
        }
    ]
    
    results = await orders_collection.aggregate(pipeline)
    return {"top_spenders": results}

@app.get("/analytics/products/best-sellers")
async def get_best_sellers(limit: int = 10):
    """Get best-selling products"""
    
    pipeline = [
        {
            "$unwind": "$items"
        },
        {
            "$group": {
                "_id": "$items.product_id",
                "product_name": {"$first": "$items.name"},
                "total_sold": {"$sum": "$items.quantity"},
                "total_revenue": {"$sum": {"$multiply": ["$items.price", "$items.quantity"]}},
                "order_count": {"$sum": 1}
            }
        },
        {
            "$sort": {"total_sold": -1}
        },
        {
            "$limit": limit
        },
        {
            "$project": {
                "product_id": "$_id",
                "product_name": 1,
                "total_sold": 1,
                "total_revenue": 1,
                "order_count": 1,
                "_id": 0
            }
        }
    ]
    
    results = await orders_collection.aggregate(pipeline)
    return {"best_sellers": results}

@app.get("/analytics/sales/daily-trend")
async def get_daily_sales_trend(days: int = 30):
    """Get daily sales trend"""
    
    pipeline = [
        {
            "$match": {
                "created_at": {
                    "$gte": datetime.now() - timedelta(days=days)
                }
            }
        },
        {
            "$group": {
                "_id": {
                    "$dateToString": {
                        "format": "%Y-%m-%d",
                        "date": "$created_at"
                    }
                },
                "daily_sales": {"$sum": "$total_amount"},
                "daily_orders": {"$sum": 1}
            }
        },
        {
            "$sort": {"_id": 1}
        },
        {
            "$project": {
                "date": "$_id",
                "daily_sales": 1,
                "daily_orders": 1,
                "_id": 0
            }
        }
    ]
    
    results = await orders_collection.aggregate(pipeline)
    return {"daily_trend": results}

@app.get("/analytics/customers/retention")
async def get_customer_retention():
    """Get customer retention analytics"""
    
    pipeline = [
        {
            "$group": {
                "_id": "$customer_id",
                "first_order": {"$min": "$created_at"},
                "last_order": {"$max": "$created_at"},
                "total_orders": {"$sum": 1},
                "total_spent": {"$sum": "$total_amount"}
            }
        },
        {
            "$group": {
                "_id": None,
                "new_customers": {"$sum": 1},
                "repeat_customers": {
                    "$sum": {
                        "$cond": [{"$gt": ["$total_orders", 1]}, 1, 0]
                    }
                },
                "average_orders_per_customer": {"$avg": "$total_orders"},
                "average_spent_per_customer": {"$avg": "$total_spent"}
            }
        },
        {
            "$project": {
                "_id": 0,
                "new_customers": 1,
                "repeat_customers": 1,
                "retention_rate": {
                    "$multiply": [
                        {"$divide": ["$repeat_customers", "$new_customers"]},
                        100
                    ]
                },
                "average_orders_per_customer": 1,
                "average_spent_per_customer": 1
            }
        }
    ]
    
    results = await orders_collection.aggregate(pipeline)
    
    if results:
        return results[0]
    
    return {
        "new_customers": 0,
        "repeat_customers": 0,
        "retention_rate": 0,
        "average_orders_per_customer": 0,
        "average_spent_per_customer": 0
    }

# Demo endpoints
@app.post("/demo/create-sample-orders")
async def create_sample_orders():
    """Create sample orders for aggregation demos"""
    
    # Sample orders data
    sample_orders = [
        {
            "customer_id": ObjectId(),
            "total_amount": 299.99,
            "status": OrderStatus.DELIVERED.value,
            "created_at": datetime.now() - timedelta(days=5),
            "items": [
                {"product_id": ObjectId(), "name": "Laptop", "price": 299.99, "quantity": 1, "category": "Electronics"}
            ]
        },
        {
            "customer_id": ObjectId(),
            "total_amount": 159.98,
            "status": OrderStatus.SHIPPED.value,
            "created_at": datetime.now() - timedelta(days=3),
            "items": [
                {"product_id": ObjectId(), "name": "Mouse", "price": 29.99, "quantity": 2, "category": "Electronics"},
                {"product_id": ObjectId(), "name": "Keyboard", "price": 99.99, "quantity": 1, "category": "Electronics"}
            ]
        },
        {
            "customer_id": ObjectId(),
            "total_amount": 89.97,
            "status": OrderStatus.PENDING.value,
            "created_at": datetime.now() - timedelta(days=1),
            "items": [
                {"product_id": ObjectId(), "name": "Book", "price": 29.99, "quantity": 3, "category": "Books"}
            ]
        }
    ]
    
    created_orders = []
    for order_data in sample_orders:
        result = await orders_collection.insert_one(order_data)
        created_orders.append(str(result.inserted_id))
    
    return {
        "message": f"Created {len(created_orders)} sample orders",
        "order_ids": created_orders,
        "total_amount": sum(order["total_amount"] for order in sample_orders)
    }

@app.get("/demo/pipeline-examples")
async def get_pipeline_examples():
    """Get examples of common aggregation pipelines"""
    
    return {
        "examples": {
            "daily_sales": [
                {"$match": {"status": "delivered"}},
                {"$group": {
                    "_id": {"$dateToString": {"format": "%Y-%m-%d", "date": "$created_at"}},
                    "daily_sales": {"$sum": "$total_amount"}
                }},
                {"$sort": {"_id": 1}}
            ],
            "top_customers": [
                {"$group": {
                    "_id": "$customer_id",
                    "total_spent": {"$sum": "$total_amount"},
                    "order_count": {"$sum": 1}
                }},
                {"$sort": {"total_spent": -1}},
                {"$limit": 10}
            ],
            "category_sales": [
                {"$unwind": "$items"},
                {"$group": {
                    "_id": "$items.category",
                    "total_sales": {"$sum": {"$multiply": ["$items.price", "$items.quantity"]}}
                }},
                {"$sort": {"total_sales": -1}}
            ]
        },
        "stages_explained": {
            "$match": "Filter documents",
            "$group": "Group documents and calculate aggregations",
            "$sort": "Sort results",
            "$limit": "Limit number of results",
            "$project": "Select/reshape fields",
            "$unwind": "Deconstruct array fields"
        }
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "MongoDB Aggregation Pipelines",
        "features": [
            "Data analysis and reporting",
            "Multi-stage processing",
            "Grouping and aggregation",
            "Data transformation"
        ],
        "endpoints": {
            "sales_summary": "/analytics/sales/summary",
            "sales_by_category": "/analytics/sales/by-category",
            "top_spenders": "/analytics/customers/top-spenders",
            "best_sellers": "/analytics/products/best-sellers",
            "daily_trend": "/analytics/sales/daily-trend",
            "customer_retention": "/analytics/customers/retention"
        },
        "demo": {
            "create_orders": "/demo/create-sample-orders",
            "pipeline_examples": "/demo/pipeline-examples"
        },
        "aggregation_stages": [
            "$match", "$group", "$sort", "$limit", "$project", "$unwind",
            "$lookup", "$addFields", "$replaceRoot", "$facet", "$bucket"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
