"""
Day 023 Solution: File Upload & Storage Management
Demonstrates file upload handling and storage management.
"""

from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum
import os
import uuid
import shutil
from pathlib import Path

app = FastAPI(
    title="File Upload & Storage Management",
    description="Comprehensive file upload and storage system",
    version="1.0.0"
)

# Enums
class FileType(str, Enum):
    IMAGE = "image"
    DOCUMENT = "document"
    VIDEO = "video"
    AUDIO = "audio"
    ARCHIVE = "archive"
    OTHER = "other"

class UploadStatus(str, Enum):
    PENDING = "pending"
    UPLOADING = "uploading"
    COMPLETED = "completed"
    FAILED = "failed"

# Models
class FileMetadata(BaseModel):
    file_id: str
    original_filename: str
    stored_filename: str
    file_type: FileType
    mime_type: str
    file_size: int
    upload_time: datetime
    status: UploadStatus
    download_count: int = 0
    tags: List[str] = []

class FileUploadResponse(BaseModel):
    file_id: str
    original_filename: str
    file_size: int
    file_type: FileType
    upload_time: datetime
    status: UploadStatus
    download_url: str

# Mock File Storage System
class MockFileStorage:
    def __init__(self):
        self.storage_dir = Path("./storage")
        self.storage_dir.mkdir(exist_ok=True)
        
        # Create subdirectories
        for file_type in FileType:
            (self.storage_dir / file_type.value).mkdir(exist_ok=True)
        
        self.files = {}
        self.next_file_id = 1
    
    def _determine_file_type(self, filename: str, mime_type: str) -> FileType:
        """Determine file type based on extension and mime type"""
        extension = filename.lower().split('.')[-1] if '.' in filename else ''
        
        # Image types
        if mime_type.startswith('image/') or extension in ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'svg']:
            return FileType.IMAGE
        
        # Document types
        elif mime_type.startswith('text/') or extension in ['pdf', 'doc', 'docx', 'txt', 'rtf']:
            return FileType.DOCUMENT
        
        # Video types
        elif mime_type.startswith('video/') or extension in ['mp4', 'avi', 'mov', 'wmv', 'flv']:
            return FileType.VIDEO
        
        # Audio types
        elif mime_type.startswith('audio/') or extension in ['mp3', 'wav', 'ogg', 'flac']:
            return FileType.AUDIO
        
        # Archive types
        elif extension in ['zip', 'rar', '7z', 'tar', 'gz']:
            return FileType.ARCHIVE
        
        return FileType.OTHER
    
    async def save_file(self, file: UploadFile, tags: List[str] = None) -> FileMetadata:
        """Save uploaded file to storage"""
        file_id = f"file_{self.next_file_id:06d}"
        self.next_file_id += 1
        
        # Determine file type
        file_type = self._determine_file_type(file.filename, file.content_type or "")
        
        # Generate stored filename
        stored_filename = f"{file_id}_{file.filename}"
        
        # Create file path
        file_path = self.storage_dir / file_type.value / stored_filename
        
        try:
            # Save file
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            
            # Get file size
            file_size = file_path.stat().st_size
            
            # Create metadata
            metadata = FileMetadata(
                file_id=file_id,
                original_filename=file.filename,
                stored_filename=stored_filename,
                file_type=file_type,
                mime_type=file.content_type or "application/octet-stream",
                file_size=file_size,
                upload_time=datetime.now(),
                status=UploadStatus.COMPLETED,
                tags=tags or []
            )
            
            self.files[file_id] = metadata
            return metadata
        
        except Exception as e:
            # Clean up on failure
            if file_path.exists():
                file_path.unlink()
            
            raise HTTPException(status_code=500, detail=f"File upload failed: {str(e)}")
    
    def get_file_metadata(self, file_id: str) -> Optional[FileMetadata]:
        """Get file metadata"""
        return self.files.get(file_id)
    
    def list_files(self, file_type: Optional[FileType] = None, tags: Optional[List[str]] = None) -> List[FileMetadata]:
        """List files with optional filtering"""
        files = list(self.files.values())
        
        # Filter by file type
        if file_type:
            files = [f for f in files if f.file_type == file_type]
        
        # Filter by tags
        if tags:
            files = [f for f in files if any(tag in f.tags for tag in tags)]
        
        return sorted(files, key=lambda x: x.upload_time, reverse=True)
    
    def delete_file(self, file_id: str) -> bool:
        """Delete file from storage"""
        metadata = self.files.get(file_id)
        if not metadata:
            return False
        
        # Delete physical file
        file_path = self.storage_dir / metadata.file_type.value / metadata.stored_filename
        if file_path.exists():
            file_path.unlink()
        
        # Remove metadata
        del self.files[file_id]
        return True
    
    def get_file_path(self, file_id: str) -> Optional[Path]:
        """Get file path for download"""
        metadata = self.files.get(file_id)
        if not metadata:
            return None
        
        return self.storage_dir / metadata.file_type.value / metadata.stored_filename
    
    def increment_download_count(self, file_id: str) -> bool:
        """Increment download count"""
        metadata = self.files.get(file_id)
        if metadata:
            metadata.download_count += 1
            return True
        return False
    
    def get_storage_stats(self) -> dict:
        """Get storage statistics"""
        total_files = len(self.files)
        total_size = sum(f.file_size for f in self.files.values())
        
        # Group by file type
        files_by_type = {}
        for file_type in FileType:
            type_files = [f for f in self.files.values() if f.file_type == file_type]
            files_by_type[file_type.value] = {
                "count": len(type_files),
                "size": sum(f.file_size for f in type_files)
            }
        
        return {
            "total_files": total_files,
            "total_size": total_size,
            "files_by_type": files_by_type,
            "storage_directory": str(self.storage_dir)
        }

# Initialize storage system
storage = MockFileStorage()

# API Endpoints
@app.post("/upload/", response_model=FileUploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    tags: Optional[List[str]] = None
):
    """Upload a file"""
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file selected")
    
    # Check file size (mock limit - in real implementation, check before saving)
    if hasattr(file, 'size') and file.size > 100 * 1024 * 1024:  # 100MB limit
        raise HTTPException(status_code=400, detail="File too large")
    
    try:
        metadata = await storage.save_file(file, tags)
        
        return FileUploadResponse(
            file_id=metadata.file_id,
            original_filename=metadata.original_filename,
            file_size=metadata.file_size,
            file_type=metadata.file_type,
            upload_time=metadata.upload_time,
            status=metadata.status,
            download_url=f"/download/{metadata.file_id}"
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@app.post("/upload/multiple", response_model=List[FileUploadResponse])
async def upload_multiple_files(
    files: List[UploadFile] = File(...),
    tags: Optional[List[str]] = None
):
    """Upload multiple files"""
    if not files:
        raise HTTPException(status_code=400, detail="No files selected")
    
    results = []
    
    for file in files:
        if not file.filename:
            continue
        
        try:
            metadata = await storage.save_file(file, tags)
            
            results.append(FileUploadResponse(
                file_id=metadata.file_id,
                original_filename=metadata.original_filename,
                file_size=metadata.file_size,
                file_type=metadata.file_type,
                upload_time=metadata.upload_time,
                status=metadata.status,
                download_url=f"/download/{metadata.file_id}"
            ))
        
        except Exception as e:
            # Log error but continue with other files
            print(f"Failed to upload {file.filename}: {str(e)}")
    
    if not results:
        raise HTTPException(status_code=500, detail="No files were uploaded successfully")
    
    return results

@app.get("/files/{file_id}/metadata", response_model=FileMetadata)
async def get_file_metadata(file_id: str):
    """Get file metadata"""
    metadata = storage.get_file_metadata(file_id)
    if not metadata:
        raise HTTPException(status_code=404, detail="File not found")
    
    return metadata

@app.get("/files/", response_model=List[FileMetadata])
async def list_files(
    file_type: Optional[FileType] = None,
    tags: Optional[List[str]] = None
):
    """List files with optional filtering"""
    files = storage.list_files(file_type, tags)
    return files

@app.get("/download/{file_id}")
async def download_file(file_id: str):
    """Download a file"""
    file_path = storage.get_file_path(file_id)
    if not file_path or not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    # Increment download count
    storage.increment_download_count(file_id)
    
    metadata = storage.get_file_metadata(file_id)
    
    return FileResponse(
        path=file_path,
        filename=metadata.original_filename,
        media_type=metadata.mime_type
    )

@app.delete("/files/{file_id}")
async def delete_file(file_id: str):
    """Delete a file"""
    success = storage.delete_file(file_id)
    if not success:
        raise HTTPException(status_code=404, detail="File not found")
    
    return {"message": f"File {file_id} deleted successfully"}

@app.get("/storage/stats")
async def get_storage_stats():
    """Get storage statistics"""
    return storage.get_storage_stats()

# File management endpoints
@app.post("/files/{file_id}/tags")
async def add_file_tags(file_id: str, tags: List[str]):
    """Add tags to a file"""
    metadata = storage.get_file_metadata(file_id)
    if not metadata:
        raise HTTPException(status_code=404, detail="File not found")
    
    # Add new tags (avoid duplicates)
    for tag in tags:
        if tag not in metadata.tags:
            metadata.tags.append(tag)
    
    return {"message": f"Tags added to file {file_id}", "tags": metadata.tags}

@app.delete("/files/{file_id}/tags")
async def remove_file_tags(file_id: str, tags: List[str]):
    """Remove tags from a file"""
    metadata = storage.get_file_metadata(file_id)
    if not metadata:
        raise HTTPException(status_code=404, detail="File not found")
    
    # Remove tags
    for tag in tags:
        if tag in metadata.tags:
            metadata.tags.remove(tag)
    
    return {"message": f"Tags removed from file {file_id}", "tags": metadata.tags}

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "File Upload & Storage Management",
        "features": [
            "Single and multiple file uploads",
            "File type detection",
            "Metadata management",
            "Download tracking",
            "Tag-based organization",
            "Storage statistics"
        ],
        "endpoints": {
            "upload": "/upload/",
            "upload_multiple": "/upload/multiple",
            "list_files": "/files/",
            "file_metadata": "/files/{file_id}/metadata",
            "download": "/download/{file_id}",
            "delete_file": "/files/{file_id}",
            "storage_stats": "/storage/stats",
            "add_tags": "/files/{file_id}/tags",
            "remove_tags": "/files/{file_id}/tags"
        },
        "file_types": [t.value for t in FileType],
        "supported_formats": {
            "images": ["jpg", "jpeg", "png", "gif", "bmp", "svg"],
            "documents": ["pdf", "doc", "docx", "txt", "rtf"],
            "videos": ["mp4", "avi", "mov", "wmv", "flv"],
            "audio": ["mp3", "wav", "ogg", "flac"],
            "archives": ["zip", "rar", "7z", "tar", "gz"]
        },
        "limits": {
            "max_file_size": "100MB",
            "max_files_per_request": 10
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
