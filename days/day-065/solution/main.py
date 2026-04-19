"""
Day 065 Solution: Advanced API Pagination & Streaming
Demonstrates sophisticated pagination patterns and data streaming.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, AsyncGenerator
from datetime import datetime
from enum import Enum
import asyncio

app = FastAPI(
    title="Advanced API Pagination & Streaming",
    description="Sophisticated pagination patterns and data streaming demonstration",
    version="1.0.0"
)

# Enums
class PaginationType(str, Enum):
    OFFSET = "offset"
    CURSOR = "cursor"
    PAGE = "page"
    SEEK = "seek"

class StreamingType(str, Enum):
    SERVER_SENT_EVENTS = "sse"
    CHUNKED = "chunked"
    WEBSOCKET = "websocket"
    POLLING = "polling"

class SortDirection(str, Enum):
    ASC = "asc"
    DESC = "desc"

# Models
class PaginationParams(BaseModel):
    type: PaginationType = PaginationType.OFFSET
    page: int = Field(default=1, ge=1)
    size: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)
    cursor: Optional[str] = None
    seek_value: Optional[str] = None

class SortParams(BaseModel):
    field: str
    direction: SortDirection = SortDirection.ASC

class PaginationMeta(BaseModel):
    total: int
    page: int
    size: int
    pages: int
    has_next: bool
    has_prev: bool
    next_cursor: Optional[str] = None
    prev_cursor: Optional[str] = None

class PaginatedResponse(BaseModel):
    data: List[Dict[str, Any]]
    pagination: PaginationMeta
    took_ms: float

class StreamChunk(BaseModel):
    id: str
    data: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.now)
    chunk_number: int
    total_chunks: int
    is_last: bool = False

class StreamSession(BaseModel):
    id: str
    stream_type: StreamingType
    created_at: datetime = Field(default_factory=datetime.now)
    last_activity: datetime = Field(default_factory=datetime.now)
    chunk_count: int = 0
    is_active: bool = True
    metadata: Dict[str, Any] = {}

# Advanced Pagination Manager
class AdvancedPaginationManager:
    def __init__(self):
        self.data_store = {}
        self.stream_sessions = {}
        self.next_session_id = 1
        self.next_chunk_id = 1
    
    def add_data(self, collection: str, data: List[Dict[str, Any]]):
        """Add data to collection"""
        if collection not in self.data_store:
            self.data_store[collection] = []
        self.data_store[collection].extend(data)
    
    def paginate_offset(self, collection: str, params: PaginationParams,
                      sort_params: Optional[SortParams] = None) -> PaginatedResponse:
        """Offset-based pagination"""
        start_time = datetime.now()
        
        data = self.data_store.get(collection, [])
        
        # Apply sorting
        if sort_params:
            data = self._sort_data(data, sort_params)
        
        # Apply offset and limit
        offset = params.offset if params.offset > 0 else (params.page - 1) * params.size
        paginated_data = data[offset:offset + params.size]
        
        # Calculate pagination metadata
        total = len(data)
        pages = (total + params.size - 1) // params.size
        current_page = (offset // params.size) + 1
        
        pagination_meta = PaginationMeta(
            total=total,
            page=current_page,
            size=params.size,
            pages=pages,
            has_next=offset + params.size < total,
            has_prev=offset > 0
        )
        
        end_time = datetime.now()
        took_ms = (end_time - start_time).total_seconds() * 1000
        
        return PaginatedResponse(
            data=paginated_data,
            pagination=pagination_meta,
            took_ms=took_ms
        )
    
    def paginate_cursor(self, collection: str, params: PaginationParams,
                      sort_params: Optional[SortParams] = None) -> PaginatedResponse:
        """Cursor-based pagination"""
        start_time = datetime.now()
        
        data = self.data_store.get(collection, [])
        
        # Apply sorting
        if sort_params:
            data = self._sort_data(data, sort_params)
        
        # Find cursor position
        if params.cursor:
            cursor_index = self._find_cursor_position(data, params.cursor)
            if cursor_index != -1:
                paginated_data = data[cursor_index + 1:cursor_index + 1 + params.size]
            else:
                paginated_data = []
        else:
            paginated_data = data[:params.size]
        
        # Calculate pagination metadata
        total = len(data)
        has_next = len(paginated_data) == params.size and (
            (self._find_cursor_position(data, params.cursor) + params.size) < total if params.cursor else params.size < total
        )
        
        # Generate next/prev cursors
        next_cursor = None
        prev_cursor = None
        
        if paginated_data:
            next_cursor = self._generate_cursor(paginated_data[-1])
            if params.cursor:
                prev_cursor = self._generate_cursor(data[0])
        
        pagination_meta = PaginationMeta(
            total=total,
            page=1,  # Not applicable for cursor pagination
            size=params.size,
            pages=1,  # Not applicable for cursor pagination
            has_next=has_next,
            has_prev=params.cursor is not None,
            next_cursor=next_cursor,
            prev_cursor=prev_cursor
        )
        
        end_time = datetime.now()
        took_ms = (end_time - start_time).total_seconds() * 1000
        
        return PaginatedResponse(
            data=paginated_data,
            pagination=pagination_meta,
            took_ms=took_ms
        )
    
    def paginate_seek(self, collection: str, params: PaginationParams,
                    sort_params: Optional[SortParams] = None) -> PaginatedResponse:
        """Seek-based pagination"""
        start_time = datetime.now()
        
        data = self.data_store.get(collection, [])
        
        # Apply sorting
        if sort_params:
            data = self._sort_data(data, sort_params)
        
        # Find seek position
        if params.seek_value and sort_params:
            seek_index = self._find_seek_position(data, params.seek_value, sort_params.field)
            if seek_index != -1:
                paginated_data = data[seek_index + 1:seek_index + 1 + params.size]
            else:
                paginated_data = []
        else:
            paginated_data = data[:params.size]
        
        # Calculate pagination metadata
        total = len(data)
        has_next = len(paginated_data) == params.size and (
            (self._find_seek_position(data, params.seek_value, sort_params.field) + params.size) < total 
            if params.seek_value and sort_params else params.size < total
        )
        
        pagination_meta = PaginationMeta(
            total=total,
            page=1,  # Not applicable for seek pagination
            size=params.size,
            pages=1,  # Not applicable for seek pagination
            has_next=has_next,
            has_prev=params.seek_value is not None
        )
        
        end_time = datetime.now()
        took_ms = (end_time - start_time).total_seconds() * 1000
        
        return PaginatedResponse(
            data=paginated_data,
            pagination=pagination_meta,
            took_ms=took_ms
        )
    
    def _sort_data(self, data: List[Dict[str, Any]], sort_params: SortParams) -> List[Dict[str, Any]]:
        """Sort data based on parameters"""
        reverse = sort_params.direction == SortDirection.DESC
        
        try:
            return sorted(data, key=lambda x: x.get(sort_params.field, ""), reverse=reverse)
        except (TypeError, KeyError):
            return data
    
    def _find_cursor_position(self, data: List[Dict[str, Any]], cursor: str) -> int:
        """Find position of cursor in data"""
        try:
            # Decode cursor (simplified - just use index)
            cursor_index = int(cursor.split("_")[1]) if "_" in cursor else 0
            return cursor_index
        except (ValueError, IndexError):
            return -1
    
    def _generate_cursor(self, item: Dict[str, Any]) -> str:
        """Generate cursor for item"""
        # Simplified cursor generation
        item_id = item.get("id", "")
        return f"cursor_{item_id}"
    
    def _find_seek_position(self, data: List[Dict[str, Any]], seek_value: str, field: str) -> int:
        """Find position of seek value in data"""
        for i, item in enumerate(data):
            if str(item.get(field, "")) == str(seek_value):
                return i
        return -1
    
    async def create_stream_session(self, stream_type: StreamingType,
                                metadata: Dict[str, Any] = None) -> str:
        """Create streaming session"""
        session_id = f"session_{self.next_session_id:06d}"
        self.next_session_id += 1
        
        session = StreamSession(
            id=session_id,
            stream_type=stream_type,
            metadata=metadata or {}
        )
        
        self.stream_sessions[session_id] = session
        return session_id
    
    async def stream_data(self, session_id: str, data: List[Dict[str, Any]],
                        chunk_size: int = 10) -> AsyncGenerator[StreamChunk, None]:
        """Stream data in chunks"""
        session = self.stream_sessions.get(session_id)
        if not session:
            raise ValueError("Stream session not found")
        
        total_chunks = (len(data) + chunk_size - 1) // chunk_size
        
        for i in range(0, len(data), chunk_size):
            chunk_data = data[i:i + chunk_size]
            chunk_number = i // chunk_size + 1
            
            chunk = StreamChunk(
                id=f"chunk_{self.next_chunk_id:06d}",
                self.next_chunk_id += 1,
                data=chunk_data,
                chunk_number=chunk_number,
                total_chunks=total_chunks,
                is_last=chunk_number == total_chunks
            )
            
            session.chunk_count += 1
            session.last_activity = datetime.now()
            
            yield chunk
            
            # Add small delay for demonstration
            await asyncio.sleep(0.1)
    
    def get_stream_session(self, session_id: str) -> Optional[StreamSession]:
        """Get stream session by ID"""
        return self.stream_sessions.get(session_id)
    
    def get_pagination_statistics(self) -> Dict[str, Any]:
        """Get pagination statistics"""
        total_items = sum(len(data) for data in self.data_store.values())
        total_collections = len(self.data_store)
        active_sessions = len([s for s in self.stream_sessions.values() if s.is_active])
        
        return {
            "total_collections": total_collections,
            "total_items": total_items,
            "active_stream_sessions": active_sessions,
            "total_stream_sessions": len(self.stream_sessions),
            "average_items_per_collection": total_items / total_collections if total_collections > 0 else 0
        }

# Initialize pagination manager
pagination_manager = AdvancedPaginationManager()

# Add sample data
sample_users = [
    {"id": 1, "name": "Alice", "email": "alice@example.com", "age": 25, "created_at": "2023-01-01"},
    {"id": 2, "name": "Bob", "email": "bob@example.com", "age": 30, "created_at": "2023-01-02"},
    {"id": 3, "name": "Charlie", "email": "charlie@example.com", "age": 35, "created_at": "2023-01-03"},
    {"id": 4, "name": "Diana", "email": "diana@example.com", "age": 28, "created_at": "2023-01-04"},
    {"id": 5, "name": "Eve", "email": "eve@example.com", "age": 32, "created_at": "2023-01-05"},
    {"id": 6, "name": "Frank", "email": "frank@example.com", "age": 27, "created_at": "2023-01-06"},
    {"id": 7, "name": "Grace", "email": "grace@example.com", "age": 29, "created_at": "2023-01-07"},
    {"id": 8, "name": "Henry", "email": "henry@example.com", "age": 31, "created_at": "2023-01-08"},
    {"id": 9, "name": "Iris", "email": "iris@example.com", "age": 26, "created_at": "2023-01-09"},
    {"id": 10, "name": "Jack", "email": "jack@example.com", "age": 33, "created_at": "2023-01-10"}
]

pagination_manager.add_data("users", sample_users)

# API Endpoints
@app.post("/paginate/{collection}")
async def paginate_collection(collection: str, pagination_params: PaginationParams,
                          sort_params: Optional[SortParams] = None):
    """Paginate collection with specified method"""
    
    if collection not in pagination_manager.data_store:
        raise HTTPException(status_code=404, detail="Collection not found")
    
    if pagination_params.type == PaginationType.OFFSET:
        result = pagination_manager.paginate_offset(collection, pagination_params, sort_params)
    elif pagination_params.type == PaginationType.CURSOR:
        result = pagination_manager.paginate_cursor(collection, pagination_params, sort_params)
    elif pagination_params.type == PaginationType.SEEK:
        result = pagination_manager.paginate_seek(collection, pagination_params, sort_params)
    else:
        result = pagination_manager.paginate_offset(collection, pagination_params, sort_params)
    
    return result.dict()

@app.post("/stream/{collection}")
async def create_stream(collection: str, stream_type: StreamingType,
                     chunk_size: int = 5):
    """Create data stream for collection"""
    
    if collection not in pagination_manager.data_store:
        raise HTTPException(status_code=404, detail="Collection not found")
    
    session_id = await pagination_manager.create_stream_session(
        stream_type, {"collection": collection, "chunk_size": chunk_size}
    )
    
    return {
        "session_id": session_id,
        "stream_type": stream_type,
        "collection": collection,
        "chunk_size": chunk_size
    }

@app.get("/stream/{session_id}/chunks")
async def get_stream_chunks(session_id: str):
    """Get stream chunks"""
    session = pagination_manager.get_stream_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Stream session not found")
    
    collection = session.metadata.get("collection")
    chunk_size = session.metadata.get("chunk_size", 10)
    
    data = pagination_manager.data_store.get(collection, [])
    
    chunks = []
    async for chunk in pagination_manager.stream_data(session_id, data, chunk_size):
        chunks.append(chunk.dict())
    
    return {"session_id": session_id, "chunks": chunks}

@app.get("/stream/{session_id}/info")
async def get_stream_info(session_id: str):
    """Get stream session information"""
    session = pagination_manager.get_stream_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Stream session not found")
    
    return session.dict()

@app.get("/collections")
async def list_collections():
    """List all collections"""
    return {
        "collections": list(pagination_manager.data_store.keys()),
        "statistics": pagination_manager.get_pagination_statistics()
    }

@app.get("/collections/{collection}/size")
async def get_collection_size(collection: str):
    """Get collection size"""
    data = pagination_manager.data_store.get(collection, [])
    return {"collection": collection, "size": len(data)}

# Demo endpoints
@app.post("/demo/pagination-comparison")
async def pagination_comparison_demo():
    """Compare different pagination methods"""
    
    collection = "users"
    page_size = 3
    
    # Test offset pagination
    offset_params = PaginationParams(
        type=PaginationType.OFFSET,
        page=1,
        size=page_size
    )
    offset_result = pagination_manager.paginate_offset(collection, offset_params)
    
    # Test cursor pagination
    cursor_params = PaginationParams(
        type=PaginationType.CURSOR,
        size=page_size
    )
    cursor_result = pagination_manager.paginate_cursor(collection, cursor_params)
    
    # Test seek pagination
    seek_params = PaginationParams(
        type=PaginationType.SEEK,
        size=page_size,
        seek_value="3"
    )
    seek_result = pagination_manager.paginate_seek(collection, seek_params, SortParams(field="id"))
    
    return {
        "message": "Pagination comparison completed",
        "collection": collection,
        "page_size": page_size,
        "results": {
            "offset_pagination": offset_result.dict(),
            "cursor_pagination": cursor_result.dict(),
            "seek_pagination": seek_result.dict()
        },
        "comparison": {
            "offset_took_ms": offset_result.took_ms,
            "cursor_took_ms": cursor_result.took_ms,
            "seek_took_ms": seek_result.took_ms
        }
    }

@app.post("/demo/streaming-showcase")
async def streaming_showcase():
    """Demonstrate different streaming methods"""
    
    collection = "users"
    chunk_size = 2
    
    # Create different stream sessions
    stream_types = [
        StreamingType.SERVER_SENT_EVENTS,
        StreamingType.CHUNKED,
        StreamingType.POLLING
    ]
    
    sessions = []
    
    for stream_type in stream_types:
        session_id = await pagination_manager.create_stream_session(
            stream_type, {"collection": collection, "chunk_size": chunk_size}
        )
        sessions.append({
            "session_id": session_id,
            "stream_type": stream_type.value,
            "chunk_size": chunk_size
        })
    
    return {
        "message": "Streaming showcase created",
        "sessions": sessions,
        "collection": collection,
        "total_items": len(pagination_manager.data_store.get(collection, [])),
        "chunk_size": chunk_size
    }

@app.post("/demo/advanced-pagination-features")
async def advanced_pagination_features():
    """Demonstrate advanced pagination features"""
    
    collection = "users"
    
    # Test with sorting
    sort_params = SortParams(field="age", direction=SortDirection.DESC)
    pagination_params = PaginationParams(
        type=PaginationType.OFFSET,
        page=1,
        size=5
    )
    
    sorted_result = pagination_manager.paginate_offset(collection, pagination_params, sort_params)
    
    # Test cursor pagination with multiple pages
    cursor_results = []
    current_cursor = None
    
    for page in range(3):
        cursor_params = PaginationParams(
            type=PaginationType.CURSOR,
            size=3,
            cursor=current_cursor
        )
        
        result = pagination_manager.paginate_cursor(collection, cursor_params)
        cursor_results.append(result.dict())
        
        if result.pagination.has_next:
            current_cursor = result.pagination.next_cursor
        else:
            break
    
    # Test seek pagination with different values
    seek_values = ["2", "5", "8"]
    seek_results = []
    
    for seek_value in seek_values:
        seek_params = PaginationParams(
            type=PaginationType.SEEK,
            size=2,
            seek_value=seek_value
        )
        
        result = pagination_manager.paginate_seek(collection, seek_params, SortParams(field="id"))
        seek_results.append({
            "seek_value": seek_value,
            "result": result.dict()
        })
    
    return {
        "message": "Advanced pagination features demonstrated",
        "sorted_pagination": sorted_result.dict(),
        "cursor_pagination_pages": cursor_results,
        "seek_pagination_results": seek_results,
        "statistics": pagination_manager.get_pagination_statistics()
    }

@app.post("/demo/performance-comparison")
async def performance_comparison():
    """Compare performance of different pagination methods"""
    
    collection = "users"
    iterations = 10
    page_size = 5
    
    # Performance test for each pagination type
    pagination_types = [
        PaginationType.OFFSET,
        PaginationType.CURSOR,
        PaginationType.SEEK
    ]
    
    performance_results = {}
    
    for pag_type in pagination_types:
        times = []
        
        for _ in range(iterations):
            if pag_type == PaginationType.OFFSET:
                params = PaginationParams(type=pag_type, page=1, size=page_size)
                result = pagination_manager.paginate_offset(collection, params)
            elif pag_type == PaginationType.CURSOR:
                params = PaginationParams(type=pag_type, size=page_size)
                result = pagination_manager.paginate_cursor(collection, params)
            else:
                params = PaginationParams(type=pag_type, size=page_size, seek_value="1")
                result = pagination_manager.paginate_seek(collection, params, SortParams(field="id"))
            
            times.append(result.took_ms)
        
        performance_results[pag_type.value] = {
            "average_time_ms": sum(times) / len(times),
            "min_time_ms": min(times),
            "max_time_ms": max(times),
            "total_requests": iterations
        }
    
    return {
        "message": "Performance comparison completed",
        "collection": collection,
        "iterations": iterations,
        "page_size": page_size,
        "results": performance_results,
        "recommendation": "Cursor pagination is recommended for large datasets",
        "statistics": pagination_manager.get_pagination_statistics()
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API Pagination & Streaming",
        "pagination_types": [t.value for t in PaginationType],
        "streaming_types": [t.value for t in StreamingType],
        "sort_directions": [d.value for d in SortDirection],
        "endpoints": {
            "pagination": {
                "paginate": "POST /paginate/{collection}",
                "collections": "GET /collections",
                "collection_size": "GET /collections/{collection}/size"
            },
            "streaming": {
                "create_stream": "POST /stream/{collection}",
                "get_chunks": "GET /stream/{session_id}/chunks",
                "stream_info": "GET /stream/{session_id}/info"
            }
        },
        "demo": {
            "pagination_comparison": "/demo/pagination-comparison",
            "streaming_showcase": "/demo/streaming-showcase",
            "advanced_features": "/demo/advanced-pagination-features",
            "performance_comparison": "/demo/performance-comparison"
        },
        "features": [
            "Multiple pagination strategies (offset, cursor, seek)",
            "Advanced sorting capabilities",
            "Data streaming with chunks",
            "Session management",
            "Performance optimization",
            "Metadata tracking",
            "Real-time streaming",
            "Chunked data delivery"
        ],
        "pagination_concepts": {
            "offset_pagination": "Traditional page number and size pagination",
            "cursor_pagination": "Efficient cursor-based pagination for large datasets",
            "seek_pagination": "Seek-based pagination for sorted data",
            "page_pagination": "Simple page-based pagination"
        },
        "streaming_concepts": {
            "server_sent_events": "Real-time server-to-client events",
            "chunked_transfer": "Data delivered in chunks",
            "websocket_streaming": "Bi-directional real-time communication",
            "polling_streaming": "Periodic data fetching"
        },
        "performance_considerations": {
            "offset_pagination": "Simple but inefficient for large offsets",
            "cursor_pagination": "Efficient for large datasets",
            "seek_pagination": "Optimal for sorted data access",
            "streaming": "Reduces memory usage for large datasets"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
