"""
Example 2: Auto-Generate Migrations from Models
Demonstrates how to auto-generate migrations from SQLAlchemy models.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum

app = FastAPI(title="Auto-Generated Migrations")

# Enums
class FieldType(str, Enum):
    INTEGER = "INTEGER"
    VARCHAR = "VARCHAR"
    TEXT = "TEXT"
    BOOLEAN = "BOOLEAN"
    TIMESTAMP = "TIMESTAMP"
    SERIAL = "SERIAL"

# Models for defining database models
class ColumnDef(BaseModel):
    name: str
    type: FieldType
    length: Optional[int] = None
    nullable: bool = True
    primary_key: bool = False
    unique: bool = False
    default: Optional[str] = None
    foreign_key: Optional[str] = None

class TableDef(BaseModel):
    name: str
    columns: List[ColumnDef]

class IndexDef(BaseModel):
    name: str
    table_name: str
    columns: List[str]
    unique: bool = False

# Mock current database state
class DatabaseState:
    def __init__(self):
        self.tables: Dict[str, TableDef] = {}
        self.indexes: Dict[str, IndexDef] = {}
    
    def add_table(self, table: TableDef):
        self.tables[table.name] = table
    
    def add_index(self, index: IndexDef):
        self.indexes[index.name] = index
    
    def get_table(self, name: str) -> Optional[TableDef]:
        return self.tables.get(name)
    
    def table_exists(self, name: str) -> bool:
        return name in self.tables

# Migration generator
class MigrationGenerator:
    def __init__(self):
        self.current_state = DatabaseState()
        self.target_state = DatabaseState()
    
    def compare_states(self) -> Dict[str, Any]:
        """Compare current and target database states"""
        changes = {
            "create_tables": [],
            "drop_tables": [],
            "alter_tables": {},
            "create_indexes": [],
            "drop_indexes": []
        }
        
        # Find tables to create
        for table_name, table in self.target_state.tables.items():
            if not self.current_state.table_exists(table_name):
                changes["create_tables"].append(table)
        
        # Find tables to drop
        for table_name in self.current_state.tables:
            if not self.target_state.table_exists(table_name):
                changes["drop_tables"].append(table_name)
        
        # Find table alterations
        for table_name, target_table in self.target_state.tables.items():
            if self.current_state.table_exists(table_name):
                current_table = self.current_state.get_table(table_name)
                alterations = self._compare_tables(current_table, target_table)
                if alterations:
                    changes["alter_tables"][table_name] = alterations
        
        # Find indexes to create/drop
        for index_name, index in self.target_state.indexes.items():
            if index_name not in self.current_state.indexes:
                changes["create_indexes"].append(index)
        
        for index_name in self.current_state.indexes:
            if index_name not in self.target_state.indexes:
                changes["drop_indexes"].append(index_name)
        
        return changes
    
    def _compare_tables(self, current: TableDef, target: TableDef) -> List[Dict[str, Any]]:
        """Compare two table definitions"""
        alterations = []
        
        # Current columns by name
        current_columns = {col.name: col for col in current.columns}
        target_columns = {col.name: col for col in target.columns}
        
        # Find columns to add
        for col_name, target_col in target_columns.items():
            if col_name not in current_columns:
                alterations.append({
                    "type": "add_column",
                    "column": target_col
                })
        
        # Find columns to drop
        for col_name in current_columns:
            if col_name not in target_columns:
                alterations.append({
                    "type": "drop_column",
                    "column_name": col_name
                })
        
        # Find columns to modify
        for col_name in current_columns:
            if col_name in target_columns:
                current_col = current_columns[col_name]
                target_col = target_columns[col_name]
                
                if current_col.type != target_col.type or \
                   current_col.nullable != target_col.nullable or \
                   current_col.unique != target_col.unique:
                    alterations.append({
                        "type": "modify_column",
                        "column_name": col_name,
                        "old_column": current_col,
                        "new_column": target_col
                    })
        
        return alterations
    
    def generate_migration_sql(self, changes: Dict[str, Any]) -> str:
        """Generate SQL migration from changes"""
        sql_statements = []
        
        # Create tables
        for table in changes["create_tables"]:
            sql_statements.append(self._generate_create_table_sql(table))
        
        # Drop tables
        for table_name in changes["drop_tables"]:
            sql_statements.append(f"DROP TABLE {table_name};")
        
        # Alter tables
        for table_name, alterations in changes["alter_tables"].items():
            for alteration in alterations:
                if alteration["type"] == "add_column":
                    col = alteration["column"]
                    sql_statements.append(self._generate_add_column_sql(table_name, col))
                elif alteration["type"] == "drop_column":
                    col_name = alteration["column_name"]
                    sql_statements.append(f"ALTER TABLE {table_name} DROP COLUMN {col_name};")
                elif alteration["type"] == "modify_column":
                    old_col = alteration["old_column"]
                    new_col = alteration["new_column"]
                    sql_statements.append(self._generate_modify_column_sql(table_name, old_col, new_col))
        
        # Create indexes
        for index in changes["create_indexes"]:
            sql_statements.append(self._generate_create_index_sql(index))
        
        # Drop indexes
        for index_name in changes["drop_indexes"]:
            sql_statements.append(f"DROP INDEX {index_name};")
        
        return "\n".join(sql_statements)
    
    def _generate_create_table_sql(self, table: TableDef) -> str:
        """Generate CREATE TABLE SQL"""
        columns_sql = []
        constraints = []
        
        for col in table.columns:
            col_sql = f"{col.name} {col.type}"
            
            if col.type == FieldType.VARCHAR and col.length:
                col_sql += f"({col.length})"
            
            if not col.nullable:
                col_sql += " NOT NULL"
            
            if col.default:
                col_sql += f" DEFAULT {col.default}"
            
            if col.primary_key:
                constraints.append("PRIMARY KEY")
            
            if col.unique:
                constraints.append(f"UNIQUE ({col.name})")
            
            if col.foreign_key:
                constraints.append(f"FOREIGN KEY ({col.name}) REFERENCES {col.foreign_key}")
            
            columns_sql.append(col_sql)
        
        full_sql = f"CREATE TABLE {table.name} (\n    "
        full_sql += ",\n    ".join(columns_sql + constraints)
        full_sql += "\n);"
        
        return full_sql
    
    def _generate_add_column_sql(self, table_name: str, column: ColumnDef) -> str:
        """Generate ADD COLUMN SQL"""
        col_sql = f"{column.name} {column.type}"
        
        if column.type == FieldType.VARCHAR and column.length:
            col_sql += f"({column.length})"
        
        if not column.nullable:
            col_sql += " NOT NULL"
        
        if column.default:
            col_sql += f" DEFAULT {column.default}"
        
        return f"ALTER TABLE {table_name} ADD COLUMN {col_sql};"
    
    def _generate_modify_column_sql(self, table_name: str, old_col: ColumnDef, new_col: ColumnDef) -> str:
        """Generate MODIFY COLUMN SQL"""
        col_sql = f"{new_col.name} {new_col.type}"
        
        if new_col.type == FieldType.VARCHAR and new_col.length:
            col_sql += f"({new_col.length})"
        
        if not new_col.nullable:
            col_sql += " NOT NULL"
        
        return f"ALTER TABLE {table_name} ALTER COLUMN {col_sql};"
    
    def _generate_create_index_sql(self, index: IndexDef) -> str:
        """Generate CREATE INDEX SQL"""
        index_type = "CREATE UNIQUE INDEX" if index.unique else "CREATE INDEX"
        return f"{index_type} {index.name} ON {index.table_name} ({', '.join(index.columns)});"

# Initialize systems
migration_generator = MigrationGenerator()

# Request/Response models
class ModelDefinition(BaseModel):
    tables: List[TableDef]
    indexes: List[IndexDef] = []

class MigrationResponse(BaseModel):
    migration_id: str
    description: str
    upgrade_sql: str
    downgrade_sql: str
    changes_summary: Dict[str, Any]

# Endpoints
@app.post("/migrations/auto-generate", response_model=MigrationResponse)
async def auto_generate_migration(model_def: ModelDefinition):
    """Auto-generate migration from model definitions"""
    
    # Set target state
    migration_generator.target_state = DatabaseState()
    for table in model_def.tables:
        migration_generator.target_state.add_table(table)
    for index in model_def.indexes:
        migration_generator.target_state.add_index(index)
    
    # Compare states and generate changes
    changes = migration_generator.compare_states()
    
    if not any(changes.values()):
        raise HTTPException(status_code=400, detail="No changes detected")
    
    # Generate SQL
    upgrade_sql = migration_generator.generate_migration_sql(changes)
    
    # Generate downgrade SQL (reverse operations)
    downgrade_changes = {
        "create_tables": changes["drop_tables"],
        "drop_tables": changes["create_tables"],
        "alter_tables": {},  # Simplified - would need to generate reverse alterations
        "create_indexes": changes["drop_indexes"],
        "drop_indexes": changes["create_indexes"]
    }
    
    downgrade_sql = migration_generator.generate_migration_sql(downgrade_changes)
    
    # Generate migration ID
    migration_id = f"auto_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    return MigrationResponse(
        migration_id=migration_id,
        description="Auto-generated migration",
        upgrade_sql=upgrade_sql,
        downgrade_sql=downgrade_sql,
        changes_summary=changes
    )

@app.post("/demo/define-users-model")
async def define_users_model():
    """Define users model for demonstration"""
    users_table = TableDef(
        name="users",
        columns=[
            ColumnDef(name="id", type=FieldType.SERIAL, nullable=False, primary_key=True),
            ColumnDef(name="username", type=FieldType.VARCHAR, length=50, nullable=False, unique=True),
            ColumnDef(name="email", type=FieldType.VARCHAR, length=100, nullable=False, unique=True),
            ColumnDef(name="password_hash", type=FieldType.VARCHAR, length=255, nullable=False),
            ColumnDef(name="is_active", type=FieldType.BOOLEAN, default="TRUE"),
            ColumnDef(name="created_at", type=FieldType.TIMESTAMP, default="CURRENT_TIMESTAMP")
        ]
    )
    
    users_email_index = IndexDef(
        name="ix_users_email",
        table_name="users",
        columns=["email"],
        unique=True
    )
    
    return ModelDefinition(tables=[users_table], indexes=[users_email_index])

@app.post("/demo/define-posts-model")
async def define_posts_model():
    """Define posts model for demonstration"""
    posts_table = TableDef(
        name="posts",
        columns=[
            ColumnDef(name="id", type=FieldType.SERIAL, nullable=False, primary_key=True),
            ColumnDef(name="title", type=FieldType.VARCHAR, length=200, nullable=False),
            ColumnDef(name="content", type=FieldType.TEXT),
            ColumnDef(name="user_id", type=FieldType.INTEGER, nullable=False, foreign_key="users.id"),
            ColumnDef(name="is_published", type=FieldType.BOOLEAN, default="FALSE"),
            ColumnDef(name="created_at", type=FieldType.TIMESTAMP, default="CURRENT_TIMESTAMP")
        ]
    )
    
    posts_user_index = IndexDef(
        name="ix_posts_user_id",
        table_name="posts",
        columns=["user_id"]
    )
    
    return ModelDefinition(tables=[posts_table], indexes=[posts_user_index])

@app.post("/demo/define-updated-users-model")
async def define_updated_users_model():
    """Define updated users model (with bio field)"""
    users_table = TableDef(
        name="users",
        columns=[
            ColumnDef(name="id", type=FieldType.SERIAL, nullable=False, primary_key=True),
            ColumnDef(name="username", type=FieldType.VARCHAR, length=50, nullable=False, unique=True),
            ColumnDef(name="email", type=FieldType.VARCHAR, length=100, nullable=False, unique=True),
            ColumnDef(name="password_hash", type=FieldType.VARCHAR, length=255, nullable=False),
            ColumnDef(name="bio", type=FieldType.TEXT),  # New field
            ColumnDef(name="is_active", type=FieldType.BOOLEAN, default="TRUE"),
            ColumnDef(name="created_at", type=FieldType.TIMESTAMP, default="CURRENT_TIMESTAMP")
        ]
    )
    
    return ModelDefinition(tables=[users_table])

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Auto-Generated Migrations",
        "workflow": [
            "1. Define model with TableDef and ColumnDef",
            "2. POST to /migrations/auto-generate",
            "3. Get upgrade/downgrade SQL automatically"
        ],
        "demo_endpoints": {
            "users_model": "/demo/define-users-model",
            "posts_model": "/demo/define-posts-model",
            "updated_users": "/demo/define-updated-users-model"
        },
        "field_types": [field.value for field in FieldType]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
