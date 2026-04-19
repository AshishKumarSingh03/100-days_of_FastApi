# Day 043 - Tasks

## Task 1: Basic Filters

Implement simple field-based filters (equals, greater than, less than).

---

## Task 2: Search Functionality

Add full-text search across multiple fields.

---

## Task 3: Date Range Filters

Filter by date ranges (created_at, updated_at).

---

## Task 4: Multiple Value Filters

Support IN operator for tags, categories, etc.

---

## Task 5: Advanced Filter Syntax

Create JSON-based complex filters:
```json
{
  "and": [
    {"field": "price", "op": "gte", "value": 100},
    {"or": [
      {"field": "category", "op": "eq", "value": "electronics"},
      {"field": "category", "op": "eq", "value": "books"}
    ]}
  ]
}
```

---

## 🧪 Assignment

Build **Advanced Filtering System**:
- Support all comparison operators
- Logical operators (AND, OR, NOT)
- Nested filters
- Search with ranking
- Filter validation
- Performance optimized with indexes

**Next Day:** Sorting & Query Optimization
