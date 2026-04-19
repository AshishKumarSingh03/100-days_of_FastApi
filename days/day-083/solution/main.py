"""
Day 083 Solution: Advanced API Data Synchronization
Demonstrates sophisticated data synchronization patterns and conflict resolution.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio

app = FastAPI(
    title="Advanced API Data Synchronization",
    description="Sophisticated data synchronization patterns and conflict resolution demonstration",
    version="1.0.0"
)

# Enums
class SyncType(str, Enum):
    BIDIRECTIONAL = "bidirectional"
    UNIDIRECTIONAL = "unidirectional"
    MASTER_SLAVE = "master_slave"
    PEER_TO_PEER = "peer_to_peer"

class ConflictResolution(str, Enum):
    LAST_WRITE_WINS = "last_write_wins"
    FIRST_WRITE_WINS = "first_write_wins"
    MANUAL = "manual"
    MERGE = "merge"
    CUSTOM = "custom"

class SyncStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CONFLICT = "conflict"

# Models
class DataSource(BaseModel):
    id: str
    name: str
    type: str
    endpoint: str
    is_primary: bool = False
    last_sync: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.now)

class SyncRule(BaseModel):
    id: str
    name: str
    source_id: str
    target_id: str
    sync_type: SyncType
    conflict_resolution: ConflictResolution
    field_mappings: Dict[str, str] = {}
    filters: Dict[str, Any] = {}
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.now)

class SyncJob(BaseModel):
    id: str
    rule_id: str
    status: SyncStatus
    started_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    records_processed: int = 0
    records_failed: int = 0
    conflicts_detected: int = 0
    error_message: Optional[str] = None

class DataRecord(BaseModel):
    id: str
    source_id: str
    data: Dict[str, Any]
    version: int = 1
    last_modified: datetime = Field(default_factory=datetime.now)
    checksum: str
    is_deleted: bool = False

class SyncConflict(BaseModel):
    id: str
    job_id: str
    record_id: str
    source_data: Dict[str, Any]
    target_data: Dict[str, Any]
    conflict_type: str
    resolution: Optional[ConflictResolution] = None
    resolved_data: Optional[Dict[str, Any]] = None
    created_at: datetime = Field(default_factory=datetime.now)

# Data Synchronization Manager
class DataSyncManager:
    def __init__(self):
        self.data_sources = {}
        self.sync_rules = {}
        self.sync_jobs = {}
        self.data_records = {}
        self.conflicts = {}
        self.next_source_id = 1
        self.next_rule_id = 1
        self.next_job_id = 1
        self.next_record_id = 1
        self.next_conflict_id = 1
        
        # Initialize default data sources
        self._initialize_default_sources()
    
    def _initialize_default_sources(self):
        """Initialize default data sources"""
        default_sources = [
            {
                "name": "Primary Database",
                "type": "postgresql",
                "endpoint": "postgresql://localhost:5432/primary",
                "is_primary": True
            },
            {
                "name": "Secondary Database",
                "type": "mysql",
                "endpoint": "mysql://localhost:3306/secondary",
                "is_primary": False
            },
            {
                "name": "Cache Layer",
                "type": "redis",
                "endpoint": "redis://localhost:6379",
                "is_primary": False
            }
        ]
        
        for source_config in default_sources:
            self.create_data_source(**source_config)
    
    def create_data_source(self, name: str, type: str, endpoint: str,
                         is_primary: bool = False) -> str:
        """Create a data source"""
        source_id = f"source_{self.next_source_id:06d}"
        self.next_source_id += 1
        
        data_source = DataSource(
            id=source_id,
            name=name,
            type=type,
            endpoint=endpoint,
            is_primary=is_primary
        )
        
        self.data_sources[source_id] = data_source
        return source_id
    
    def create_sync_rule(self, name: str, source_id: str, target_id: str,
                       sync_type: SyncType, conflict_resolution: ConflictResolution,
                       field_mappings: Dict[str, str] = None,
                       filters: Dict[str, Any] = None) -> str:
        """Create a synchronization rule"""
        rule_id = f"rule_{self.next_rule_id:06d}"
        self.next_rule_id += 1
        
        sync_rule = SyncRule(
            id=rule_id,
            name=name,
            source_id=source_id,
            target_id=target_id,
            sync_type=sync_type,
            conflict_resolution=conflict_resolution,
            field_mappings=field_mappings or {},
            filters=filters or {}
        )
        
        self.sync_rules[rule_id] = sync_rule
        return rule_id
    
    async def execute_sync_job(self, rule_id: str) -> str:
        """Execute a synchronization job"""
        rule = self.sync_rules.get(rule_id)
        if not rule:
            raise ValueError("Sync rule not found")
        
        job_id = f"job_{self.next_job_id:06d}"
        self.next_job_id += 1
        
        sync_job = SyncJob(
            id=job_id,
            rule_id=rule_id,
            status=SyncStatus.IN_PROGRESS
        )
        
        self.sync_jobs[job_id] = sync_job
        
        # Execute synchronization
        await self._perform_synchronization(job_id, rule)
        
        return job_id
    
    async def _perform_synchronization(self, job_id: str, rule: SyncRule):
        """Perform the actual synchronization"""
        job = self.sync_jobs.get(job_id)
        if not job:
            return
        
        try:
            # Get source and target data sources
            source = self.data_sources.get(rule.source_id)
            target = self.data_sources.get(rule.target_id)
            
            if not source or not target:
                raise ValueError("Source or target data source not found")
            
            # Simulate data extraction from source
            source_records = await self._extract_data(source, rule)
            
            # Process each record
            for record in source_records:
                try:
                    # Check for conflicts
                    conflict = await self._check_for_conflicts(record, target, rule)
                    
                    if conflict:
                        await self._handle_conflict(job_id, record, conflict, rule)
                        job.conflicts_detected += 1
                    else:
                        # Apply synchronization
                        await self._apply_synchronization(record, target, rule)
                        job.records_processed += 1
                
                except Exception as e:
                    job.records_failed += 1
                    print(f"Failed to sync record {record.id}: {str(e)}")
            
            # Update data source last sync time
            source.last_sync = datetime.now()
            target.last_sync = datetime.now()
            
            job.status = SyncStatus.COMPLETED
            job.completed_at = datetime.now()
            
        except Exception as e:
            job.status = SyncStatus.FAILED
            job.error_message = str(e)
            job.completed_at = datetime.now()
    
    async def _extract_data(self, source: DataSource, rule: SyncRule) -> List[DataRecord]:
        """Extract data from source"""
        # Simulate data extraction
        await asyncio.sleep(0.1)
        
        # Generate sample records
        records = []
        for i in range(10):
            record_id = f"record_{self.next_record_id:06d}"
            self.next_record_id += 1
            
            record = DataRecord(
                id=record_id,
                source_id=source.id,
                data={
                    "id": i + 1,
                    "name": f"Record {i + 1}",
                    "value": f"Value {i + 1}",
                    "timestamp": datetime.now().isoformat()
                },
                checksum=f"checksum_{i + 1}"
            )
            
            records.append(record)
        
        return records
    
    async def _check_for_conflicts(self, record: DataRecord, target: DataSource,
                                rule: SyncRule) -> Optional[SyncConflict]:
        """Check for synchronization conflicts"""
        # Simulate conflict detection
        import random
        
        # 20% chance of conflict
        if random.random() < 0.2:
            conflict_id = f"conflict_{self.next_conflict_id:06d}"
            self.next_conflict_id += 1
            
            conflict = SyncConflict(
                id=conflict_id,
                job_id="",  # Will be set by caller
                record_id=record.id,
                source_data=record.data,
                target_data={
                    "id": record.data["id"],
                    "name": f"Modified {record.data['name']}",
                    "value": f"Different {record.data['value']}",
                    "timestamp": record.data["timestamp"]
                },
                conflict_type="data_mismatch"
            )
            
            self.conflicts[conflict_id] = conflict
            return conflict
        
        return None
    
    async def _handle_conflict(self, job_id: str, record: DataRecord,
                             conflict: SyncConflict, rule: SyncRule):
        """Handle synchronization conflicts"""
        conflict.job_id = job_id
        
        if rule.conflict_resolution == ConflictResolution.LAST_WRITE_WINS:
            # Use source data (last write)
            conflict.resolution = ConflictResolution.LAST_WRITE_WINS
            conflict.resolved_data = record.data
        
        elif rule.conflict_resolution == ConflictResolution.FIRST_WRITE_WINS:
            # Use target data (first write)
            conflict.resolution = ConflictResolution.FIRST_WRITE_WINS
            conflict.resolved_data = conflict.target_data
        
        elif rule.conflict_resolution == ConflictResolution.MERGE:
            # Merge data
            merged_data = {
                "id": record.data["id"],
                "name": record.data["name"],
                "value": f"{record.data['value']} + {conflict.target_data['value']}",
                "timestamp": record.data["timestamp"],
                "merged_at": datetime.now().isoformat()
            }
            conflict.resolution = ConflictResolution.MERGE
            conflict.resolved_data = merged_data
        
        # Apply the resolved data
        if conflict.resolved_data:
            await self._apply_resolved_data(conflict.resolved_data, rule.target_id)
    
    async def _apply_synchronization(self, record: DataRecord, target: DataSource,
                                 rule: SyncRule):
        """Apply synchronization to target"""
        # Simulate applying data to target
        await asyncio.sleep(0.05)
        
        # Apply field mappings if specified
        if rule.field_mappings:
            mapped_data = {}
            for target_field, source_field in rule.field_mappings.items():
                if source_field in record.data:
                    mapped_data[target_field] = record.data[source_field]
            record.data = mapped_data
    
    async def _apply_resolved_data(self, resolved_data: Dict[str, Any], target_id: str):
        """Apply resolved conflict data to target"""
        # Simulate applying resolved data
        await asyncio.sleep(0.05)
    
    def get_sync_statistics(self) -> Dict[str, Any]:
        """Get synchronization statistics"""
        total_jobs = len(self.sync_jobs)
        total_rules = len(self.sync_rules)
        total_sources = len(self.data_sources)
        total_conflicts = len(self.conflicts)
        
        # Job status distribution
        status_counts = {}
        for job in self.sync_jobs.values():
            status = job.status.value
            status_counts[status] = status_counts.get(status, 0) + 1
        
        # Conflict resolution distribution
        resolution_counts = {}
        for conflict in self.conflicts.values():
            if conflict.resolution:
                resolution = conflict.resolution.value
                resolution_counts[resolution] = resolution_counts.get(resolution, 0) + 1
        
        return {
            "total_sync_jobs": total_jobs,
            "total_sync_rules": total_rules,
            "total_data_sources": total_sources,
            "total_conflicts": total_conflicts,
            "job_status_distribution": status_counts,
            "conflict_resolution_distribution": resolution_counts,
            "success_rate": len([j for j in self.sync_jobs.values() if j.status == SyncStatus.COMPLETED]) / total_jobs if total_jobs > 0 else 0
        }

# Initialize data sync manager
sync_manager = DataSyncManager()

# Create default sync rules
primary_id = None
secondary_id = None
cache_id = None

for source_id, source in sync_manager.data_sources.items():
    if source.is_primary:
        primary_id = source_id
    elif source.type == "mysql":
        secondary_id = source_id
    elif source.type == "redis":
        cache_id = source_id

if primary_id and secondary_id:
    sync_manager.create_sync_rule(
        "Primary to Secondary Sync",
        primary_id,
        secondary_id,
        SyncType.UNIDIRECTIONAL,
        ConflictResolution.LAST_WRITE_WINS,
        {"target_name": "name", "target_value": "value"}
    )

if primary_id and cache_id:
    sync_manager.create_sync_rule(
        "Primary to Cache Sync",
        primary_id,
        cache_id,
        SyncType.BIDIRECTIONAL,
        ConflictResolution.MERGE
    )

# API Endpoints
@app.post("/sync/data-sources")
async def create_data_source(name: str, type: str, endpoint: str,
                         is_primary: bool = False):
    """Create a data source"""
    source_id = sync_manager.create_data_source(name, type, endpoint, is_primary)
    return {"source_id": source_id, "message": "Data source created successfully"}

@app.get("/sync/data-sources")
async def list_data_sources():
    """List all data sources"""
    return {"data_sources": [source.dict() for source in sync_manager.data_sources.values()]}

@app.post("/sync/rules")
async def create_sync_rule(name: str, source_id: str, target_id: str,
                       sync_type: SyncType, conflict_resolution: ConflictResolution,
                       field_mappings: Dict[str, str] = None,
                       filters: Dict[str, Any] = None):
    """Create a synchronization rule"""
    rule_id = sync_manager.create_sync_rule(
        name, source_id, target_id, sync_type, conflict_resolution,
        field_mappings, filters
    )
    return {"rule_id": rule_id, "message": "Sync rule created successfully"}

@app.get("/sync/rules")
async def list_sync_rules():
    """List all synchronization rules"""
    return {"sync_rules": [rule.dict() for rule in sync_manager.sync_rules.values()]}

@app.post("/sync/jobs")
async def execute_sync_job(rule_id: str):
    """Execute a synchronization job"""
    job_id = await sync_manager.execute_sync_job(rule_id)
    return {"job_id": job_id, "message": "Sync job started successfully"}

@app.get("/sync/jobs")
async def list_sync_jobs():
    """List all synchronization jobs"""
    return {"sync_jobs": [job.dict() for job in sync_manager.sync_jobs.values()]}

@app.get("/sync/jobs/{job_id}")
async def get_sync_job(job_id: str):
    """Get synchronization job details"""
    job = sync_manager.sync_jobs.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Sync job not found")
    
    return job.dict()

@app.get("/sync/conflicts")
async def list_conflicts():
    """List all synchronization conflicts"""
    return {"conflicts": [conflict.dict() for conflict in sync_manager.conflicts.values()]}

@app.get("/sync/statistics")
async def get_sync_statistics():
    """Get synchronization statistics"""
    return sync_manager.get_sync_statistics()

# Demo endpoints
@app.post("/demo/bidirectional-sync")
async def bidirectional_sync_demo():
    """Demonstrate bidirectional synchronization"""
    
    # Create bidirectional sync rule
    if primary_id and secondary_id:
        rule_id = sync_manager.create_sync_rule(
            "Bidirectional Sync Demo",
            primary_id,
            secondary_id,
            SyncType.BIDIRECTIONAL,
            ConflictResolution.MERGE,
            {"name": "user_name", "email": "user_email"}
        )
        
        # Execute sync job
        job_id = await sync_manager.execute_sync_job(rule_id)
        
        # Wait for completion
        await asyncio.sleep(2)
        
        job = sync_manager.sync_jobs.get(job_id)
        
        return {
            "message": "Bidirectional synchronization demonstration completed",
            "rule_id": rule_id,
            "job_id": job_id,
            "job_status": job.status.value if job else "unknown",
            "records_processed": job.records_processed if job else 0,
            "conflicts_detected": job.conflicts_detected if job else 0
        }
    
    return {"error": "Primary and secondary data sources not found"}

@app.post("/demo/conflict-resolution")
async def conflict_resolution_demo():
    """Demonstrate different conflict resolution strategies"""
    
    resolution_strategies = [
        ConflictResolution.LAST_WRITE_WINS,
        ConflictResolution.FIRST_WRITE_WINS,
        ConflictResolution.MERGE,
        ConflictResolution.MANUAL
    ]
    
    conflict_results = []
    
    for strategy in resolution_strategies:
        # Create sync rule with specific conflict resolution
        if primary_id and secondary_id:
            rule_id = sync_manager.create_sync_rule(
                f"Conflict Resolution - {strategy.value}",
                primary_id,
                secondary_id,
                SyncType.UNIDIRECTIONAL,
                strategy
            )
            
            # Execute sync job
            job_id = await sync_manager.execute_sync_job(rule_id)
            
            # Wait for completion
            await asyncio.sleep(1)
            
            job = sync_manager.sync_jobs.get(job_id)
            
            conflict_results.append({
                "strategy": strategy.value,
                "rule_id": rule_id,
                "job_id": job_id,
                "job_status": job.status.value if job else "unknown",
                "records_processed": job.records_processed if job else 0,
                "conflicts_detected": job.conflicts_detected if job else 0
            })
    
    return {
        "message": "Conflict resolution demonstration completed",
        "conflict_results": conflict_results,
        "total_strategies_tested": len(conflict_results),
        "sync_statistics": sync_manager.get_sync_statistics()
    }

@app.post("/demo/real-time-sync")
async def real_time_sync_demo():
    """Demonstrate real-time synchronization"""
    
    # Create real-time sync rule
    if primary_id and cache_id:
        rule_id = sync_manager.create_sync_rule(
            "Real-time Sync",
            primary_id,
            cache_id,
            SyncType.BIDIRECTIONAL,
            ConflictResolution.LAST_WRITE_WINS
        )
        
        # Execute multiple sync jobs to simulate real-time sync
        job_ids = []
        for i in range(3):
            job_id = await sync_manager.execute_sync_job(rule_id)
            job_ids.append(job_id)
            await asyncio.sleep(0.5)  # Simulate interval between syncs
        
        # Get results
        job_results = []
        for job_id in job_ids:
            job = sync_manager.sync_jobs.get(job_id)
            if job:
                job_results.append({
                    "job_id": job_id,
                    "status": job.status.value,
                    "records_processed": job.records_processed,
                    "conflicts_detected": job.conflicts_detected
                })
        
        return {
            "message": "Real-time synchronization demonstration completed",
            "rule_id": rule_id,
            "sync_jobs": job_results,
            "total_syncs": len(job_results)
        }
    
    return {"error": "Primary and cache data sources not found"}

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API Data Synchronization",
        "sync_types": [t.value for t in SyncType],
        "conflict_resolutions": [r.value for r in ConflictResolution],
        "sync_statuses": [s.value for s in SyncStatus],
        "endpoints": {
            "data_sources": {
                "create": "POST /sync/data-sources",
                "list": "GET /sync/data-sources"
            },
            "sync_rules": {
                "create": "POST /sync/rules",
                "list": "GET /sync/rules"
            },
            "sync_jobs": {
                "execute": "POST /sync/jobs",
                "list": "GET /sync/jobs",
                "get": "GET /sync/jobs/{job_id}"
            },
            "conflicts": "GET /sync/conflicts",
            "statistics": "GET /sync/statistics"
        },
        "demo": {
            "bidirectional_sync": "/demo/bidirectional-sync",
            "conflict_resolution": "/demo/conflict-resolution",
            "real_time_sync": "/demo/real-time-sync"
        },
        "features": [
            "Multiple data sources support",
            "Flexible sync rules",
            "Conflict detection and resolution",
            "Real-time synchronization",
            "Bidirectional sync",
            "Field mapping",
            "Sync job monitoring",
            "Comprehensive statistics"
        ],
        "synchronization_concepts": {
            "bidirectional": "Two-way data synchronization",
            "unidirectional": "One-way data replication",
            "master_slave": "Primary-secondary architecture",
            "peer_to_peer": "Distributed synchronization"
        },
        "conflict_strategies": {
            "last_write_wins": "Most recent change takes precedence",
            "first_write_wins": "Original data is preserved",
            "merge": "Combine conflicting data",
            "manual": "Manual conflict resolution",
            "custom": "Custom resolution logic"
        },
        "sync_patterns": {
            "event_driven": "Sync triggered by data changes",
            "scheduled": "Periodic synchronization",
            "on_demand": "Manual sync initiation",
            "real_time": "Continuous synchronization"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
