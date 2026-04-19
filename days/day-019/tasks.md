# Day 019 - Tasks

## Task 1: Setup MongoDB

Install and configure MongoDB:

1. Install MongoDB locally or use Docker
2. Start MongoDB service
3. Install Motor: `pip install motor`
4. Connect to MongoDB from FastAPI

---

## Task 2: Basic CRUD with Motor

Implement document operations:

1. Create database connection dependency
2. Insert documents into collection
3. Query documents with filters
4. Update documents
5. Delete documents

---

## Task 3: Schema Design

Design MongoDB schema:

1. Embed related data (e.g., posts within user)
2. Use references for large/embedded data
3. Add indexes on query fields
4. Validate with Pydantic if needed

---

## Task 4: Advanced Queries

Use MongoDB features:

1. Aggregation pipelines
2. Text search
3. Geospatial queries
4. Array operations

---

## Task 5: Beanie ODM (Optional)

Try type-safe MongoDB:

1. Install Beanie: `pip install beanie`
2. Define Document models
3. Initialize Beanie
4. Perform CRUD with type safety

---

## 🧪 Assignment

Build **Product Catalog API** with MongoDB:

**Requirements:**
- Products with varying attributes (different categories have different specs)
- Category-based filtering
- Price range queries
- Product reviews as embedded documents
- Full-text search

**Example Schema:**
```json
{
  "name": "Laptop",
  "category": "Electronics",
  "price": 999,
  "specs": {
    "ram": "16GB",
    "storage": "512GB SSD"
  },
  "reviews": [
    {"user": "Alice", "rating": 5, "comment": "Great!"}
  ]
}
```

---

## 🚀 Advanced Challenge

1. **Change Streams**: Real-time updates on data changes
2. **Transactions**: Multi-document ACID transactions
3. **Sharding**: Distribute data across servers
4. **Replica Sets**: High availability setup

**Next Day:** Mini Project - User & Orders API with Database
