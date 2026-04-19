"""
Day 086 Solution: Advanced API Data Transformation
Demonstrates sophisticated data transformation patterns and ETL processes.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio

app = FastAPI(
    title="Advanced API Data Transformation",
    description="Sophisticated data transformation patterns and ETL processes demonstration",
    version="1.0.0"
)

# Enums
class TransformType(str, Enum):
    FILTER = "filter"
    MAP = "map"
    AGGREGATE = "aggregate"
    JOIN = "join"
    SPLIT = "split"
    ENRICH = "enrich"
    VALIDATE = "validate"

class DataType(str, Enum):
    JSON = "json"
    CSV = "csv"
    XML = "xml"
    PARQUET = "parquet"
    AVRO = "avro"

class JobStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

# Models
class TransformRule(BaseModel):
    id: str
    name: str
    transform_type: TransformType
    source_field: Optional[str] = None
    target_field: Optional[str] = None
    condition: Optional[Dict[str, Any]] = None
    transformation: Dict[str, Any] = {}
    created_at: datetime = Field(default_factory=datetime.now)

class DataPipeline(BaseModel):
    id: str
    name: str
    description: str
    source_type: DataType
    target_type: DataType
    transform_rules: List[str] = []
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.now)

class TransformJob(BaseModel):
    id: str
    pipeline_id: str
    status: JobStatus
    input_data: List[Dict[str, Any]] = []
    output_data: List[Dict[str, Any]] = []
    records_processed: int = 0
    records_failed: int = 0
    started_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None

class DataSchema(BaseModel):
    id: str
    name: str
    data_type: DataType
    fields: List[Dict[str, Any]] = []
    constraints: Dict[str, Any] = {}
    created_at: datetime = Field(default_factory=datetime.now)

# Data Transformation Manager
class DataTransformManager:
    def __init__(self):
        self.transform_rules = {}
        self.pipelines = {}
        self.transform_jobs = {}
        self.data_schemas = {}
        self.next_rule_id = 1
        self.next_pipeline_id = 1
        self.next_job_id = 1
        self.next_schema_id = 1
        
        # Initialize default schemas and rules
        self._initialize_default_schemas()
        self._initialize_default_rules()
    
    def _initialize_default_schemas(self):
        """Initialize default data schemas"""
        default_schemas = [
            {
                "name": "User Schema",
                "data_type": DataType.JSON,
                "fields": [
                    {"name": "id", "type": "integer", "required": True},
                    {"name": "name", "type": "string", "required": True},
                    {"name": "email", "type": "string", "required": True},
                    {"name": "age", "type": "integer", "required": False}
                ]
            },
            {
                "name": "Order Schema",
                "data_type": DataType.JSON,
                "fields": [
                    {"name": "order_id", "type": "string", "required": True},
                    {"name": "user_id", "type": "integer", "required": True},
                    {"name": "amount", "type": "number", "required": True},
                    {"name": "status", "type": "string", "required": True}
                ]
            }
        ]
        
        for schema_config in default_schemas:
            self.create_data_schema(**schema_config)
    
    def _initialize_default_rules(self):
        """Initialize default transformation rules"""
        default_rules = [
            {
                "name": "Filter Active Users",
                "transform_type": TransformType.FILTER,
                "condition": {"status": "active"},
                "transformation": {"keep_if": "status == 'active'"}
            },
            {
                "name": "Map User Fields",
                "transform_type": TransformType.MAP,
                "source_field": "user_name",
                "target_field": "full_name",
                "transformation": {"function": "uppercase"}
            },
            {
                "name": "Aggregate Order Amounts",
                "transform_type": TransformType.AGGREGATE,
                "transformation": {
                    "operation": "sum",
                    "field": "amount",
                    "group_by": "user_id"
                }
            },
            {
                "name": "Enrich User Data",
                "transform_type": TransformType.ENRICH,
                "transformation": {
                    "add_fields": {
                        "created_date": "current_timestamp",
                        "is_premium": "membership_level == 'premium'"
                    }
                }
            }
        ]
        
        for rule_config in default_rules:
            self.create_transform_rule(**rule_config)
    
    def create_data_schema(self, name: str, data_type: DataType,
                         fields: List[Dict[str, Any]],
                         constraints: Dict[str, Any] = None) -> str:
        """Create a data schema"""
        schema_id = f"schema_{self.next_schema_id:06d}"
        self.next_schema_id += 1
        
        schema = DataSchema(
            id=schema_id,
            name=name,
            data_type=data_type,
            fields=fields,
            constraints=constraints or {}
        )
        
        self.data_schemas[schema_id] = schema
        return schema_id
    
    def create_transform_rule(self, name: str, transform_type: TransformType,
                           source_field: str = None, target_field: str = None,
                           condition: Dict[str, Any] = None,
                           transformation: Dict[str, Any] = None) -> str:
        """Create a transformation rule"""
        rule_id = f"rule_{self.next_rule_id:06d}"
        self.next_rule_id += 1
        
        rule = TransformRule(
            id=rule_id,
            name=name,
            transform_type=transform_type,
            source_field=source_field,
            target_field=target_field,
            condition=condition,
            transformation=transformation or {}
        )
        
        self.transform_rules[rule_id] = rule
        return rule_id
    
    def create_pipeline(self, name: str, description: str,
                      source_type: DataType, target_type: DataType,
                      transform_rules: List[str]) -> str:
        """Create a data pipeline"""
        pipeline_id = f"pipeline_{self.next_pipeline_id:06d}"
        self.next_pipeline_id += 1
        
        pipeline = DataPipeline(
            id=pipeline_id,
            name=name,
            description=description,
            source_type=source_type,
            target_type=target_type,
            transform_rules=transform_rules
        )
        
        self.pipelines[pipeline_id] = pipeline
        return pipeline_id
    
    async def execute_transform_job(self, pipeline_id: str,
                                input_data: List[Dict[str, Any]]) -> str:
        """Execute a transformation job"""
        pipeline = self.pipelines.get(pipeline_id)
        if not pipeline:
            raise ValueError("Pipeline not found")
        
        job_id = f"job_{self.next_job_id:06d}"
        self.next_job_id += 1
        
        job = TransformJob(
            id=job_id,
            pipeline_id=pipeline_id,
            status=JobStatus.RUNNING,
            input_data=input_data
        )
        
        self.transform_jobs[job_id] = job
        
        # Execute transformation
        await self._execute_pipeline_transformation(job, pipeline)
        
        return job_id
    
    async def _execute_pipeline_transformation(self, job: TransformJob,
                                           pipeline: DataPipeline):
        """Execute pipeline transformation"""
        try:
            transformed_data = job.input_data.copy()
            
            # Apply each transformation rule
            for rule_id in pipeline.transform_rules:
                rule = self.transform_rules.get(rule_id)
                if not rule:
                    continue
                
                transformed_data = await self._apply_transformation_rule(
                    transformed_data, rule
                )
            
            job.output_data = transformed_data
            job.records_processed = len(transformed_data)
            job.status = JobStatus.COMPLETED
            job.completed_at = datetime.now()
            
        except Exception as e:
            job.status = JobStatus.FAILED
            job.error_message = str(e)
            job.completed_at = datetime.now()
    
    async def _apply_transformation_rule(self, data: List[Dict[str, Any]],
                                      rule: TransformRule) -> List[Dict[str, Any]]:
        """Apply a single transformation rule"""
        if rule.transform_type == TransformType.FILTER:
            return await self._apply_filter_transform(data, rule)
        elif rule.transform_type == TransformType.MAP:
            return await self._apply_map_transform(data, rule)
        elif rule.transform_type == TransformType.AGGREGATE:
            return await self._apply_aggregate_transform(data, rule)
        elif rule.transform_type == TransformType.JOIN:
            return await self._apply_join_transform(data, rule)
        elif rule.transform_type == TransformType.SPLIT:
            return await self._apply_split_transform(data, rule)
        elif rule.transform_type == TransformType.ENRICH:
            return await self._apply_enrich_transform(data, rule)
        elif rule.transform_type == TransformType.VALIDATE:
            return await self._apply_validate_transform(data, rule)
        
        return data
    
    async def _apply_filter_transform(self, data: List[Dict[str, Any]],
                                   rule: TransformRule) -> List[Dict[str, Any]]:
        """Apply filter transformation"""
        condition = rule.condition or {}
        filtered_data = []
        
        for record in data:
            if self._evaluate_condition(record, condition):
                filtered_data.append(record)
        
        return filtered_data
    
    async def _apply_map_transform(self, data: List[Dict[str, Any]],
                                  rule: TransformRule) -> List[Dict[str, Any]]:
        """Apply map transformation"""
        if not rule.source_field or not rule.target_field:
            return data
        
        mapped_data = []
        for record in data:
            new_record = record.copy()
            
            if rule.source_field in record:
                transformation = rule.transformation.get("function", "identity")
                
                if transformation == "uppercase":
                    new_record[rule.target_field] = str(record[rule.source_field]).upper()
                elif transformation == "lowercase":
                    new_record[rule.target_field] = str(record[rule.source_field]).lower()
                elif transformation == "identity":
                    new_record[rule.target_field] = record[rule.source_field]
            
            mapped_data.append(new_record)
        
        return mapped_data
    
    async def _apply_aggregate_transform(self, data: List[Dict[str, Any]],
                                       rule: TransformRule) -> List[Dict[str, Any]]:
        """Apply aggregate transformation"""
        transformation = rule.transformation
        operation = transformation.get("operation", "sum")
        field = transformation.get("field", "value")
        group_by = transformation.get("group_by")
        
        if not group_by:
            # Simple aggregation
            if operation == "sum":
                total = sum(record.get(field, 0) for record in data)
                return [{"aggregated_value": total}]
            elif operation == "count":
                return [{"aggregated_value": len(data)}]
            elif operation == "avg":
                values = [record.get(field, 0) for record in data]
                avg = sum(values) / len(values) if values else 0
                return [{"aggregated_value": avg}]
        
        # Grouped aggregation
        groups = {}
        for record in data:
            key = record.get(group_by, "unknown")
            if key not in groups:
                groups[key] = []
            groups[key].append(record.get(field, 0))
        
        result = []
        for group_key, values in groups.items():
            if operation == "sum":
                result.append({group_by: group_key, "aggregated_value": sum(values)})
            elif operation == "count":
                result.append({group_by: group_key, "aggregated_value": len(values)})
            elif operation == "avg":
                avg = sum(values) / len(values) if values else 0
                result.append({group_by: group_key, "aggregated_value": avg})
        
        return result
    
    async def _apply_join_transform(self, data: List[Dict[str, Any]],
                                  rule: TransformRule) -> List[Dict[str, Any]]:
        """Apply join transformation"""
        # Simplified join implementation
        return data
    
    async def _apply_split_transform(self, data: List[Dict[str, Any]],
                                   rule: TransformRule) -> List[Dict[str, Any]]:
        """Apply split transformation"""
        # Simplified split implementation
        return data
    
    async def _apply_enrich_transform(self, data: List[Dict[str, Any]],
                                    rule: TransformRule) -> List[Dict[str, Any]]:
        """Apply enrich transformation"""
        transformation = rule.transformation
        add_fields = transformation.get("add_fields", {})
        
        enriched_data = []
        for record in data:
            new_record = record.copy()
            
            for field_name, field_expr in add_fields.items():
                if field_expr == "current_timestamp":
                    new_record[field_name] = datetime.now().isoformat()
                elif field_expr.startswith("membership_level"):
                    new_record[field_name] = record.get("membership_level", "basic")
            
            enriched_data.append(new_record)
        
        return enriched_data
    
    async def _apply_validate_transform(self, data: List[Dict[str, Any]],
                                     rule: TransformRule) -> List[Dict[str, Any]]:
        """Apply validation transformation"""
        validated_data = []
        
        for record in data:
            is_valid = True
            validation_errors = []
            
            # Simple validation logic
            if "email" in record:
                import re
                if not re.match(r"[^@]+@[^@]+\.[^@]+", record["email"]):
                    is_valid = False
                    validation_errors.append("Invalid email format")
            
            if "age" in record:
                if not isinstance(record["age"], int) or record["age"] < 0:
                    is_valid = False
                    validation_errors.append("Invalid age value")
            
            new_record = record.copy()
            new_record["_is_valid"] = is_valid
            new_record["_validation_errors"] = validation_errors
            
            validated_data.append(new_record)
        
        return validated_data
    
    def _evaluate_condition(self, record: Dict[str, Any],
                          condition: Dict[str, Any]) -> bool:
        """Evaluate a condition against a record"""
        for field, expected_value in condition.items():
            if field not in record:
                return False
            
            if record[field] != expected_value:
                return False
        
        return True
    
    def get_transformation_statistics(self) -> Dict[str, Any]:
        """Get transformation statistics"""
        total_rules = len(self.transform_rules)
        total_pipelines = len(self.pipelines)
        total_jobs = len(self.transform_jobs)
        total_schemas = len(self.data_schemas)
        
        # Rule type distribution
        rule_type_counts = {}
        for rule in self.transform_rules.values():
            rule_type = rule.transform_type.value
            rule_type_counts[rule_type] = rule_type_counts.get(rule_type, 0) + 1
        
        # Job status distribution
        job_status_counts = {}
        for job in self.transform_jobs.values():
            status = job.status.value
            job_status_counts[status] = job_status_counts.get(status, 0) + 1
        
        # Calculate success rate
        completed_jobs = [j for j in self.transform_jobs.values() if j.status == JobStatus.COMPLETED]
        success_rate = len(completed_jobs) / total_jobs if total_jobs > 0 else 0
        
        return {
            "total_transform_rules": total_rules,
            "total_pipelines": total_pipelines,
            "total_jobs": total_jobs,
            "total_schemas": total_schemas,
            "rule_type_distribution": rule_type_counts,
            "job_status_distribution": job_status_counts,
            "success_rate": success_rate,
            "average_records_processed": sum(j.records_processed for j in self.transform_jobs.values()) / total_jobs if total_jobs > 0 else 0
        }

# Initialize data transform manager
transform_manager = DataTransformManager()

# Create default pipeline
user_transform_rules = [
    rule_id for rule_id, rule in transform_manager.transform_rules.items()
    if "user" in rule.name.lower() or "enrich" in rule.name.lower()
]

if user_transform_rules:
    transform_manager.create_pipeline(
        "User Data Pipeline",
        "Transform and enrich user data",
        DataType.JSON,
        DataType.JSON,
        user_transform_rules
    )

# API Endpoints
@app.post("/transform/schemas")
async def create_data_schema(name: str, data_type: DataType,
                         fields: List[Dict[str, Any]],
                         constraints: Dict[str, Any] = None):
    """Create a data schema"""
    schema_id = transform_manager.create_data_schema(name, data_type, fields, constraints)
    return {"schema_id": schema_id, "message": "Data schema created successfully"}

@app.get("/transform/schemas")
async def list_data_schemas():
    """List all data schemas"""
    return {"schemas": [schema.dict() for schema in transform_manager.data_schemas.values()]}

@app.post("/transform/rules")
async def create_transform_rule(name: str, transform_type: TransformType,
                           source_field: str = None, target_field: str = None,
                           condition: Dict[str, Any] = None,
                           transformation: Dict[str, Any] = None):
    """Create a transformation rule"""
    rule_id = transform_manager.create_transform_rule(
        name, transform_type, source_field, target_field, condition, transformation
    )
    return {"rule_id": rule_id, "message": "Transform rule created successfully"}

@app.get("/transform/rules")
async def list_transform_rules():
    """List all transformation rules"""
    return {"rules": [rule.dict() for rule in transform_manager.transform_rules.values()]}

@app.post("/transform/pipelines")
async def create_pipeline(name: str, description: str,
                      source_type: DataType, target_type: DataType,
                      transform_rules: List[str]):
    """Create a data pipeline"""
    pipeline_id = transform_manager.create_pipeline(
        name, description, source_type, target_type, transform_rules
    )
    return {"pipeline_id": pipeline_id, "message": "Pipeline created successfully"}

@app.get("/transform/pipelines")
async def list_pipelines():
    """List all data pipelines"""
    return {"pipelines": [pipeline.dict() for pipeline in transform_manager.pipelines.values()]}

@app.post("/transform/jobs")
async def execute_transform_job(pipeline_id: str, input_data: List[Dict[str, Any]]):
    """Execute a transformation job"""
    job_id = await transform_manager.execute_transform_job(pipeline_id, input_data)
    return {"job_id": job_id, "message": "Transform job started successfully"}

@app.get("/transform/jobs/{job_id}")
async def get_transform_job(job_id: str):
    """Get transformation job details"""
    job = transform_manager.transform_jobs.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Transform job not found")
    
    return job.dict()

@app.get("/transform/statistics")
async def get_transformation_statistics():
    """Get transformation statistics"""
    return transform_manager.get_transformation_statistics()

# Demo endpoints
@app.post("/demo/etl-pipeline")
async def etl_pipeline_demo():
    """Demonstrate complete ETL pipeline"""
    
    # Sample input data
    sample_data = [
        {"id": 1, "name": "John Doe", "email": "john@example.com", "age": 30, "status": "active"},
        {"id": 2, "name": "Jane Smith", "email": "jane@example.com", "age": 25, "status": "inactive"},
        {"id": 3, "name": "Bob Johnson", "email": "bob@example.com", "age": 35, "status": "active"},
        {"id": 4, "name": "Alice Brown", "email": "alice@example.com", "age": 28, "status": "active"}
    ]
    
    # Get user data pipeline
    user_pipeline = None
    for pipeline in transform_manager.pipelines.values():
        if "user" in pipeline.name.lower():
            user_pipeline = pipeline
            break
    
    if not user_pipeline:
        return {"error": "User pipeline not found"}
    
    # Execute ETL job
    job_id = await transform_manager.execute_transform_job(user_pipeline.id, sample_data)
    
    # Wait for completion
    await asyncio.sleep(2)
    
    job = transform_manager.transform_jobs.get(job_id)
    
    return {
        "message": "ETL pipeline demonstration completed",
        "pipeline_id": user_pipeline.id,
        "job_id": job_id,
        "input_records": len(sample_data),
        "output_records": len(job.output_data) if job else 0,
        "transformation_results": job.output_data if job else [],
        "job_status": job.status.value if job else "unknown"
    }

@app.post("/demo/data-aggregation")
async def data_aggregation_demo():
    """Demonstrate data aggregation transformations"""
    
    # Sample order data
    order_data = [
        {"user_id": 1, "amount": 100.0, "order_date": "2023-01-01"},
        {"user_id": 1, "amount": 50.0, "order_date": "2023-01-02"},
        {"user_id": 2, "amount": 75.0, "order_date": "2023-01-01"},
        {"user_id": 2, "amount": 125.0, "order_date": "2023-01-03"},
        {"user_id": 3, "amount": 200.0, "order_date": "2023-01-02"}
    ]
    
    # Create aggregation pipeline
    aggregate_rules = [
        rule_id for rule_id, rule in transform_manager.transform_rules.items()
        if rule.transform_type == TransformType.AGGREGATE
    ]
    
    if aggregate_rules:
        pipeline_id = transform_manager.create_pipeline(
            "Order Aggregation Pipeline",
            "Aggregate order data by user",
            DataType.JSON,
            DataType.JSON,
            aggregate_rules
        )
        
        # Execute aggregation job
        job_id = await transform_manager.execute_transform_job(pipeline_id, order_data)
        
        # Wait for completion
        await asyncio.sleep(1)
        
        job = transform_manager.transform_jobs.get(job_id)
        
        return {
            "message": "Data aggregation demonstration completed",
            "pipeline_id": pipeline_id,
            "job_id": job_id,
            "input_orders": len(order_data),
            "aggregated_results": job.output_data if job else [],
            "job_status": job.status.value if job else "unknown"
        }
    
    return {"error": "Aggregation rules not found"}

@app.post("/demo/data-enrichment")
async def data_enrichment_demo():
    """Demonstrate data enrichment transformations"""
    
    # Sample basic user data
    basic_data = [
        {"user_id": 1, "name": "John", "membership_level": "premium"},
        {"user_id": 2, "name": "Jane", "membership_level": "basic"},
        {"user_id": 3, "name": "Bob", "membership_level": "premium"}
    ]
    
    # Create enrichment pipeline
    enrich_rules = [
        rule_id for rule_id, rule in transform_manager.transform_rules.items()
        if rule.transform_type == TransformType.ENRICH
    ]
    
    if enrich_rules:
        pipeline_id = transform_manager.create_pipeline(
            "Data Enrichment Pipeline",
            "Enrich user data with additional fields",
            DataType.JSON,
            DataType.JSON,
            enrich_rules
        )
        
        # Execute enrichment job
        job_id = await transform_manager.execute_transform_job(pipeline_id, basic_data)
        
        # Wait for completion
        await asyncio.sleep(1)
        
        job = transform_manager.transform_jobs.get(job_id)
        
        return {
            "message": "Data enrichment demonstration completed",
            "pipeline_id": pipeline_id,
            "job_id": job_id,
            "input_records": len(basic_data),
            "enriched_results": job.output_data if job else [],
            "job_status": job.status.value if job else "unknown"
        }
    
    return {"error": "Enrichment rules not found"}

@app.post("/demo/data-validation")
async def data_validation_demo():
    """Demonstrate data validation transformations"""
    
    # Sample data with validation issues
    invalid_data = [
        {"id": 1, "name": "John", "email": "john@example.com", "age": 30},
        {"id": 2, "name": "Jane", "email": "invalid-email", "age": 25},
        {"id": 3, "name": "Bob", "email": "bob@example.com", "age": -5},
        {"id": 4, "name": "Alice", "email": "alice@test.com", "age": 28}
    ]
    
    # Create validation pipeline
    validation_rules = [
        rule_id for rule_id, rule in transform_manager.transform_rules.items()
        if rule.transform_type == TransformType.VALIDATE
    ]
    
    if validation_rules:
        pipeline_id = transform_manager.create_pipeline(
            "Data Validation Pipeline",
            "Validate data quality and integrity",
            DataType.JSON,
            DataType.JSON,
            validation_rules
        )
        
        # Execute validation job
        job_id = await transform_manager.execute_transform_job(pipeline_id, invalid_data)
        
        # Wait for completion
        await asyncio.sleep(1)
        
        job = transform_manager.transform_jobs.get(job_id)
        
        # Count validation results
        valid_records = len([r for r in job.output_data if r.get("_is_valid", False)]) if job else 0
        invalid_records = len([r for r in job.output_data if not r.get("_is_valid", True)]) if job else 0
        
        return {
            "message": "Data validation demonstration completed",
            "pipeline_id": pipeline_id,
            "job_id": job_id,
            "input_records": len(invalid_data),
            "valid_records": valid_records,
            "invalid_records": invalid_records,
            "validation_results": job.output_data if job else [],
            "job_status": job.status.value if job else "unknown"
        }
    
    return {"error": "Validation rules not found"}

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API Data Transformation",
        "transform_types": [t.value for t in TransformType],
        "data_types": [d.value for d in DataType],
        "job_statuses": [s.value for s in JobStatus],
        "endpoints": {
            "schemas": {
                "create": "POST /transform/schemas",
                "list": "GET /transform/schemas"
            },
            "rules": {
                "create": "POST /transform/rules",
                "list": "GET /transform/rules"
            },
            "pipelines": {
                "create": "POST /transform/pipelines",
                "list": "GET /transform/pipelines"
            },
            "jobs": {
                "execute": "POST /transform/jobs",
                "get": "GET /transform/jobs/{job_id}"
            },
            "statistics": "GET /transform/statistics"
        },
        "demo": {
            "etl_pipeline": "/demo/etl-pipeline",
            "data_aggregation": "/demo/data-aggregation",
            "data_enrichment": "/demo/data-enrichment",
            "data_validation": "/demo/data-validation"
        },
        "features": [
            "Multiple transformation types",
            "Data schema management",
            "ETL pipeline creation",
            "Real-time transformation",
            "Data validation",
            "Data enrichment",
            "Aggregation operations",
            "Job monitoring"
        ],
        "transformation_concepts": {
            "filter": "Select records based on conditions",
            "map": "Transform field values",
            "aggregate": "Group and calculate statistics",
            "join": "Combine multiple data sources",
            "split": "Divide records into multiple",
            "enrich": "Add additional data to records",
            "validate": "Check data quality and rules"
        },
        "etl_patterns": {
            "extract": "Get data from source systems",
            "transform": "Apply business rules and conversions",
            "load": "Put data into target systems",
            "streaming": "Real-time data processing",
            "batch": "Periodic bulk processing"
        },
        "data_quality": {
            "validation": "Check data against rules",
            "cleansing": "Fix data quality issues",
            "profiling": "Analyze data characteristics",
            "monitoring": "Track quality over time"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
