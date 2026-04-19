# Day 063 - Singleton & Builder Patterns

🎯 **Objective**
Master creational patterns for controlled instantiation and complex object construction.

📚 **Concepts Covered**
- Singleton pattern for single instances
- Builder pattern for complex objects
- Lazy initialization
- Thread-safe singletons
- Fluent interfaces
- Director class

## Implementation

**Singleton Pattern:**
```python
class SingletonMeta(type):
    _instances = {}
    
    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]

class DatabaseConnection(metaclass=SingletonMeta):
    def __init__(self):
        self.connection = None
    
    def connect(self):
        if self.connection is None:
            self.connection = create_connection()
        return self.connection

# Usage
db1 = DatabaseConnection()
db2 = DatabaseConnection()
print(db1 is db2)  # True - same instance
```

**Builder Pattern:**
```python
class QueryBuilder:
    def __init__(self):
        self._select = []
        self._from = None
        self._where = []
        self._order_by = []
        self._limit = None
    
    def select(self, *columns):
        self._select.extend(columns)
        return self
    
    def from_table(self, table: str):
        self._from = table
        return self
    
    def where(self, condition: str):
        self._where.append(condition)
        return self
    
    def order_by(self, column: str, desc: bool = False):
        direction = "DESC" if desc else "ASC"
        self._order_by.append(f"{column} {direction}")
        return self
    
    def limit(self, limit: int):
        self._limit = limit
        return self
    
    def build(self) -> str:
        query = f"SELECT {', '.join(self._select)} FROM {self._from}"
        
        if self._where:
            query += " WHERE " + " AND ".join(self._where)
        
        if self._order_by:
            query += " ORDER BY " + ", ".join(self._order_by)
        
        if self._limit:
            query += f" LIMIT {self._limit}"
        
        return query

# Usage
query = (QueryBuilder()
    .select("id", "name", "email")
    .from_table("users")
    .where("age > 18")
    .where("active = true")
    .order_by("created_at", desc=True)
    .limit(10)
    .build())
```

🔍 **Real-World Context**
Configuration managers, connection pools, SQL builders, report generators, API request builders
