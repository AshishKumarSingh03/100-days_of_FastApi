"""
Example 2: Data Migrations
Demonstrates data transformation and population strategies.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum

app = FastAPI(title="Data Migrations")

# Enums
class DataOperation(str, Enum):
    TRANSFORM = "transform"
    POPULATE = "populate"
    CLEANUP = "cleanup"
    VALIDATE = "validate"

class MigrationStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"

# Models
class DataMigration(BaseModel):
    id: str
    description: str
    table_name: str
    operation: DataOperation
    sql: str
    batch_size: int = 1000
    depends_on_schema: bool = True
    status: MigrationStatus
    created_at: datetime
    records_processed: int = 0
    total_records: Optional[int] = None

class MigrationBatch(BaseModel):
    batch_id: str
    migration_id: str
    start_record: int
    end_record: int
    sql: str
    status: MigrationStatus
    processed_at: datetime

# Mock data migration system
class DataMigrationSystem:
    def __init__(self):
        self.migrations: Dict[str, DataMigration] = {}
        self.batches: Dict[str, MigrationBatch] = {}
        self.next_id = 1
        self.next_batch_id = 1
    
    def create_data_migration(
        self,
        description: str,
        table_name: str,
        operation: DataOperation,
        sql: str,
        batch_size: int = 1000,
        depends_on_schema: bool = True
    ) -> DataMigration:
        """Create data migration"""
        migration_id = f"data_{self.next_id:03d}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.next_id += 1
        
        migration = DataMigration(
            id=migration_id,
            description=description,
            table_name=table_name,
            operation=operation,
            sql=sql,
            batch_size=batch_size,
            depends_on_schema=depends_on_schema,
            status=MigrationStatus.PENDING,
            created_at=datetime.now()
        )
        
        self.migrations[migration_id] = migration
        return migration
    
    def execute_data_migration(self, migration_id: str) -> bool:
        """Execute data migration with batching"""
        if migration_id not in self.migrations:
            return False
        
        migration = self.migrations[migration_id]
        migration.status = MigrationStatus.RUNNING
        
        try:
            if migration.operation == DataOperation.TRANSFORM:
                self._execute_transform_migration(migration)
            elif migration.operation == DataOperation.POPULATE:
                self._execute_populate_migration(migration)
            elif migration.operation == DataOperation.CLEANUP:
                self._execute_cleanup_migration(migration)
            elif migration.operation == DataOperation.VALIDATE:
                self._execute_validate_migration(migration)
            
            migration.status = MigrationStatus.COMPLETED
            return True
        
        except Exception as e:
            migration.status = MigrationStatus.FAILED
            print(f"Data migration failed: {e}")
            return False
    
    def _execute_transform_migration(self, migration: DataMigration):
        """Execute data transformation migration"""
        print(f"Transforming data in {migration.table_name}")
        print(f"SQL: {migration.sql}")
        
        # Simulate batch processing
        total_records = self._get_table_record_count(migration.table_name)
        migration.total_records = total_records
        
        for batch_start in range(0, total_records, migration.batch_size):
            batch_end = min(batch_start + migration.batch_size, total_records)
            
            batch_sql = f"{migration.sql} LIMIT {migration.batch_size} OFFSET {batch_start}"
            
            print(f"Processing batch {batch_start}-{batch_end}")
            migration.records_processed += batch_end - batch_start
        
        print(f"Transformed {migration.records_processed} records")
    
    def _execute_populate_migration(self, migration: DataMigration):
        """Execute data population migration"""
        print(f"Populating data in {migration.table_name}")
        print(f"SQL: {migration.sql}")
        
        # For populate operations, execute once
        print("Executing population SQL...")
        migration.records_processed = self._execute_sql_and_count_affected(migration.sql)
        
        print(f"Populated {migration.records_processed} records")
    
    def _execute_cleanup_migration(self, migration: DataMigration):
        """Execute data cleanup migration"""
        print(f"Cleaning up data in {migration.table_name}")
        print(f"SQL: {migration.sql}")
        
        # For cleanup operations, execute once
        print("Executing cleanup SQL...")
        migration.records_processed = self._execute_sql_and_count_affected(migration.sql)
        
        print(f"Cleaned up {migration.records_processed} records")
    
    def _execute_validate_migration(self, migration: DataMigration):
        """Execute data validation migration"""
        print(f"Validating data in {migration.table_name}")
        print(f"SQL: {migration.sql}")
        
        # For validation, check all records
        total_records = self._get_table_record_count(migration.table_name)
        migration.total_records = total_records
        
        invalid_records = 0
        for batch_start in range(0, total_records, migration.batch_size):
            batch_end = min(batch_start + migration.batch_size, total_records)
            
            batch_sql = f"{migration.sql} LIMIT {migration.batch_size} OFFSET {batch_start}"
            batch_invalid = self._execute_validation_sql(batch_sql)
            invalid_records += batch_invalid
            
            migration.records_processed += batch_end - batch_start
        
        print(f"Validation complete. Found {invalid_records} invalid records")
    
    def _get_table_record_count(self, table_name: str) -> int:
        """Get record count for table (mock)"""
        # Mock different table sizes
        table_sizes = {
            "users": 10000,
            "posts": 50000,
            "comments": 100000,
            "orders": 25000
        }
        return table_sizes.get(table_name, 1000)
    
    def _execute_sql_and_count_affected(self, sql: str) -> int:
        """Execute SQL and return affected row count (mock)"""
        # Mock different affected counts based on SQL
        if "UPDATE" in sql:
            return 5000
        elif "INSERT" in sql:
            return 1000
        elif "DELETE" in sql:
            return 100
        return 0
    
    def _execute_validation_sql(self, sql: str) -> int:
        """Execute validation SQL and return invalid count (mock)"""
        # Mock validation results
        return 5
    
    def rollback_data_migration(self, migration_id: str) -> bool:
        """Rollback data migration"""
        if migration_id not in self.migrations:
            return False
        
        migration = self.migrations[migration_id]
        
        if migration.status != MigrationStatus.COMPLETED:
            return False
        
        print(f"Rolling back data migration {migration_id}")
        
        # Generate rollback SQL based on operation
        if migration.operation == DataOperation.TRANSFORM:
            rollback_sql = self._generate_transform_rollback_sql(migration.sql)
        elif migration.operation == DataOperation.POPULATE:
            rollback_sql = f"DELETE FROM {migration.table_name} WHERE migrated = TRUE;"
        elif migration.operation == DataOperation.CLEANUP:
            rollback_sql = "-- Cannot rollback cleanup operations"
        else:
            rollback_sql = "-- Validation operations cannot be rolled back"
        
        print(f"Rollback SQL: {rollback_sql}")
        
        migration.status = MigrationStatus.PENDING
        migration.records_processed = 0
        return True
    
    def _generate_transform_rollback_sql(self, original_sql: str) -> str:
        """Generate rollback SQL for transform operations"""
        # Simple mock - in real implementation would parse SQL
        if "SET full_name" in original_sql:
            return "UPDATE users SET full_name = NULL;"
        elif "SET status" in original_sql:
            return "UPDATE users SET status = 'old_status';"
        else:
            return "-- Rollback SQL not generated"
    
    def get_migration_status(self, migration_id: str) -> Optional[DataMigration]:
        """Get migration status"""
        return self.migrations.get(migration_id)
    
    def list_migrations(self) -> List[DataMigration]:
        """List all data migrations"""
        return list(self.migrations.values())

# Initialize system
data_migration_system = DataMigrationSystem()

# Endpoints
@app.post("/migrations/data", response_model=DataMigration)
async def create_data_migration(
    description: str,
    table_name: str,
    operation: DataOperation,
    sql: str,
    batch_size: int = 1000
):
    """Create data migration"""
    return data_migration_system.create_data_migration(
        description, table_name, operation, sql, batch_size
    )

@app.post("/migrations/data/{migration_id}/execute")
async def execute_data_migration(migration_id: str):
    """Execute data migration"""
    success = data_migration_system.execute_data_migration(migration_id)
    
    if not success:
        raise HTTPException(status_code=400, detail="Failed to execute data migration")
    
    migration = data_migration_system.get_migration_status(migration_id)
    return {
        "message": f"Data migration {migration_id} executed successfully",
        "records_processed": migration.records_processed,
        "total_records": migration.total_records
    }

@app.post("/migrations/data/{migration_id}/rollback")
async def rollback_data_migration(migration_id: str):
    """Rollback data migration"""
    success = data_migration_system.rollback_data_migration(migration_id)
    
    if not success:
        raise HTTPException(status_code=400, detail="Failed to rollback data migration")
    
    return {"message": f"Data migration {migration_id} rolled back successfully"}

@app.get("/migrations/data", response_model=List[DataMigration])
async def list_data_migrations():
    """List all data migrations"""
    return data_migration_system.list_migrations()

@app.get("/migrations/data/{migration_id}", response_model=DataMigration)
async def get_data_migration(migration_id: str):
    """Get data migration details"""
    migration = data_migration_system.get_migration_status(migration_id)
    if not migration:
        raise HTTPException(status_code=404, detail="Data migration not found")
    return migration

# Demo endpoints
@app.post("/demo/create-full-name-migration")
async def create_full_name_migration():
    """Create migration to populate full_name from first_name and last_name"""
    sql = """
    UPDATE users 
    SET full_name = TRIM(CONCAT(COALESCE(first_name, ''), ' ', COALESCE(last_name, '')))
    WHERE full_name IS NULL OR full_name = '';
    """
    
    return data_migration_system.create_data_migration(
        "Populate full_name from first_name and last_name",
        "users",
        DataOperation.TRANSFORM,
        sql,
        batch_size=1000
    )

@app.post("/demo/create-user-status-migration")
async def create_user_status_migration():
    """Create migration to update user status based on activity"""
    sql = """
    UPDATE users 
    SET status = CASE 
        WHEN last_login > DATE_SUB(NOW(), INTERVAL 30 DAY) THEN 'active'
        WHEN last_login > DATE_SUB(NOW(), INTERVAL 90 DAY) THEN 'inactive'
        ELSE 'dormant'
    END
    WHERE status IS NULL;
    """
    
    return data_migration_system.create_data_migration(
        "Update user status based on last login",
        "users",
        DataOperation.TRANSFORM,
        sql,
        batch_size=2000
    )

@app.post("/demo/create-post-population-migration")
async def create_post_population_migration():
    """Create migration to populate sample posts"""
    sql = """
    INSERT INTO posts (title, content, user_id, created_at)
    SELECT 
        CONCAT('Sample Post ', FLOOR(RAND() * 1000)),
        CONCAT('This is sample content for post ', FLOOR(RAND() * 1000)),
        id,
        NOW()
    FROM users 
    WHERE id NOT IN (
        SELECT DISTINCT user_id FROM posts WHERE title LIKE 'Sample Post%'
    )
    LIMIT 1000;
    """
    
    return data_migration_system.create_data_migration(
        "Populate sample posts for users",
        "posts",
        DataOperation.POPULATE,
        sql
    )

@app.post("/demo/create-cleanup-migration")
async def create_cleanup_migration():
    """Create migration to cleanup old sessions"""
    sql = """
    DELETE FROM user_sessions 
    WHERE created_at < DATE_SUB(NOW(), INTERVAL 7 DAY)
    AND last_activity < DATE_SUB(NOW(), INTERVAL 7 DAY);
    """
    
    return data_migration_system.create_data_migration(
        "Cleanup old user sessions",
        "user_sessions",
        DataOperation.CLEANUP,
        sql
    )

@app.post("/demo/execute-all-demo-migrations")
async def execute_all_demo_migrations():
    """Execute all demo migrations"""
    # Create demo migrations
    migrations = [
        await create_full_name_migration(),
        await create_user_status_migration(),
        await create_post_population_migration(),
        await create_cleanup_migration()
    ]
    
    executed = []
    for migration in migrations:
        if data_migration_system.execute_data_migration(migration.id):
            executed.append(migration.id)
    
    return {
        "message": f"Executed {len(executed)} demo migrations",
        "executed_migrations": executed,
        "migration_details": [
            {
                "id": m.id,
                "description": m.description,
                "records_processed": m.records_processed,
                "total_records": m.total_records
            }
            for m in data_migration_system.list_migrations() if m.id in executed
        ]
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Data Migrations",
        "operations": {
            "transform": "Transform existing data",
            "populate": "Insert new data",
            "cleanup": "Remove old data",
            "validate": "Check data integrity"
        },
        "demo_migrations": {
            "full_name": "/demo/create-full-name-migration",
            "user_status": "/demo/create-user-status-migration",
            "post_population": "/demo/create-post-population-migration",
            "cleanup": "/demo/create-cleanup-migration",
            "execute_all": "/demo/execute-all-demo-migrations"
        },
        "endpoints": {
            "create": "/migrations/data",
            "execute": "/migrations/data/{id}/execute",
            "rollback": "/migrations/data/{id}/rollback",
            "list": "/migrations/data",
            "get": "/migrations/data/{id}"
        },
        "features": [
            "Batch processing for large datasets",
            "Progress tracking",
            "Rollback capabilities",
            "Multiple data operations"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
