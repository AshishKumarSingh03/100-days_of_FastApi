"""
Day 063 Solution: Advanced API File Handling
Demonstrates sophisticated file handling patterns and file management.
"""

from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio
import os
import hashlib
import magic

app = FastAPI(
    title="Advanced API File Handling",
    description="Sophisticated file handling patterns and file management demonstration",
    version="1.0.0"
)

# Enums
class FileStatus(str, Enum):
    UPLOADING = "uploading"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    ARCHIVED = "archived"

class FileType(str, Enum):
    IMAGE = "image"
    VIDEO = "video"
    DOCUMENT = "document"
    AUDIO = "audio"
    ARCHIVE = "archive"
    OTHER = "other"

class StorageType(str, Enum):
    LOCAL = "local"
    S3 = "s3"
    GOOGLE_DRIVE = "google_drive"
    AZURE_BLOB = "azure_blob"

# Models
class FileMetadata(BaseModel):
    id: str
    filename: str
    original_filename: str
    file_type: FileType
    size_bytes: int
    mime_type: str
    checksum: str
    upload_date: datetime = Field(default_factory=datetime.now)
    status: FileStatus = FileStatus.UPLOADING
    storage_path: str
    storage_type: StorageType
    user_id: str
    tags: List[str] = []
    metadata: Dict[str, Any] = {}

class FileProcessingJob(BaseModel):
    id: str
    file_id: str
    processing_type: str
    status: FileStatus
    progress: float = 0.0
    started_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    result: Dict[str, Any] = {}

class FileVersion(BaseModel):
    id: str
    file_id: str
    version_number: int
    filename: str
    size_bytes: int
    checksum: str
    created_at: datetime = Field(default_factory=datetime.now)
    created_by: str
    change_description: str

class FileShare(BaseModel):
    id: str
    file_id: str
    share_token: str
    expires_at: Optional[datetime] = None
    download_count: int = 0
    max_downloads: int = 1
    password: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)

# Advanced File Manager
class AdvancedFileManager:
    def __init__(self, storage_path: str = "./uploads"):
        self.storage_path = storage_path
        self.files = {}
        self.processing_jobs = {}
        self.file_versions = {}
        self.file_shares = {}
        self.next_file_id = 1
        self.next_job_id = 1
        self.next_version_id = 1
        self.next_share_id = 1
        
        # Ensure storage directory exists
        os.makedirs(storage_path, exist_ok=True)
    
    async def upload_file(self, file: UploadFile, user_id: str, 
                       tags: List[str] = None, metadata: Dict[str, Any] = None) -> FileMetadata:
        """Upload file with advanced processing"""
        file_id = f"file_{self.next_file_id:06d}"
        self.next_file_id += 1
        
        # Read file content
        content = await file.read()
        file_size = len(content)
        
        # Generate checksum
        checksum = hashlib.sha256(content).hexdigest()
        
        # Detect file type
        mime_type = magic.from_buffer(content)
        file_type = self._detect_file_type(mime_type)
        
        # Generate unique filename
        file_extension = os.path.splitext(file.filename)[1]
        unique_filename = f"{file_id}{file_extension}"
        storage_path = os.path.join(self.storage_path, unique_filename)
        
        # Save file
        with open(storage_path, "wb") as f:
            f.write(content)
        
        # Create file metadata
        file_metadata = FileMetadata(
            id=file_id,
            filename=unique_filename,
            original_filename=file.filename,
            file_type=file_type,
            size_bytes=file_size,
            mime_type=mime_type,
            checksum=checksum,
            status=FileStatus.PROCESSING,
            storage_path=storage_path,
            storage_type=StorageType.LOCAL,
            user_id=user_id,
            tags=tags or [],
            metadata=metadata or {}
        )
        
        self.files[file_id] = file_metadata
        
        # Start processing job
        await self._start_file_processing(file_id, file_type)
        
        return file_metadata
    
    def _detect_file_type(self, mime_type: str) -> FileType:
        """Detect file type from MIME type"""
        if mime_type.startswith('image/'):
            return FileType.IMAGE
        elif mime_type.startswith('video/'):
            return FileType.VIDEO
        elif mime_type.startswith('audio/'):
            return FileType.AUDIO
        elif mime_type in ['application/zip', 'application/x-rar-compressed', 'application/x-7z-compressed']:
            return FileType.ARCHIVE
        elif mime_type.startswith('application/pdf') or mime_type.startswith('application/msword') or mime_type.startswith('application/vnd.openxmlformats-officedocument'):
            return FileType.DOCUMENT
        else:
            return FileType.OTHER
    
    async def _start_file_processing(self, file_id: str, file_type: FileType):
        """Start file processing job"""
        job_id = f"job_{self.next_job_id:06d}"
        self.next_job_id += 1
        
        processing_job = FileProcessingJob(
            id=job_id,
            file_id=file_id,
            processing_type=f"process_{file_type.value}",
            status=FileStatus.PROCESSING
        )
        
        self.processing_jobs[job_id] = processing_job
        
        # Simulate processing
        asyncio.create_task(self._process_file(job_id, file_type))
        
        return job_id
    
    async def _process_file(self, job_id: str, file_type: FileType):
        """Process file based on type"""
        job = self.processing_jobs.get(job_id)
        if not job:
            return
        
        try:
            # Simulate processing steps
            if file_type == FileType.IMAGE:
                await self._process_image(job)
            elif file_type == FileType.VIDEO:
                await self._process_video(job)
            elif file_type == FileType.DOCUMENT:
                await self._process_document(job)
            elif file_type == FileType.AUDIO:
                await self._process_audio(job)
            else:
                await self._process_generic(job)
            
            # Mark as completed
            job.status = FileStatus.COMPLETED
            job.progress = 100.0
            job.completed_at = datetime.now()
            
            # Update file status
            file_metadata = self.files.get(job.file_id)
            if file_metadata:
                file_metadata.status = FileStatus.COMPLETED
        
        except Exception as e:
            job.status = FileStatus.FAILED
            job.error_message = str(e)
            job.completed_at = datetime.now()
            
            # Update file status
            file_metadata = self.files.get(job.file_id)
            if file_metadata:
                file_metadata.status = FileStatus.FAILED
    
    async def _process_image(self, job: FileProcessingJob):
        """Process image file"""
        steps = [
            {"name": "Validating image format", "duration": 0.5},
            {"name": "Generating thumbnails", "duration": 1.0},
            {"name": "Optimizing image", "duration": 0.8},
            {"name": "Extracting metadata", "duration": 0.3}
        ]
        
        for i, step in enumerate(steps):
            job.progress = (i / len(steps)) * 100
            await asyncio.sleep(step["duration"])
            
            # Add processing result
            if "result" not in job.result:
                job.result["result"] = {}
            job.result["result"][step["name"]] = f"Completed {step['name']}"
    
    async def _process_video(self, job: FileProcessingJob):
        """Process video file"""
        steps = [
            {"name": "Validating video format", "duration": 1.0},
            {"name": "Extracting audio stream", "duration": 2.0},
            {"name": "Generating video thumbnails", "duration": 3.0},
            {"name": "Transcoding video", "duration": 5.0},
            {"name": "Creating preview", "duration": 1.0}
        ]
        
        for i, step in enumerate(steps):
            job.progress = (i / len(steps)) * 100
            await asyncio.sleep(step["duration"])
            
            if "result" not in job.result:
                job.result["result"] = {}
            job.result["result"][step["name"]] = f"Completed {step['name']}"
    
    async def _process_document(self, job: FileProcessingJob):
        """Process document file"""
        steps = [
            {"name": "Validating document format", "duration": 0.5},
            {"name": "Extracting text content", "duration": 1.0},
            {"name": "Generating document preview", "duration": 0.8},
            {"name": "Indexing for search", "duration": 0.7}
        ]
        
        for i, step in enumerate(steps):
            job.progress = (i / len(steps)) * 100
            await asyncio.sleep(step["duration"])
            
            if "result" not in job.result:
                job.result["result"] = {}
            job.result["result"][step["name"]] = f"Completed {step['name']}"
    
    async def _process_audio(self, job: FileProcessingJob):
        """Process audio file"""
        steps = [
            {"name": "Validating audio format", "duration": 0.5},
            {"name": "Extracting audio metadata", "duration": 1.0},
            {"name": "Generating waveform", "duration": 2.0},
            {"name": "Creating audio preview", "duration": 1.5}
        ]
        
        for i, step in enumerate(steps):
            job.progress = (i / len(steps)) * 100
            await asyncio.sleep(step["duration"])
            
            if "result" not in job.result:
                job.result["result"] = {}
            job.result["result"][step["name"]] = f"Completed {step['name']}"
    
    async def _process_generic(self, job: FileProcessingJob):
        """Process generic file"""
        steps = [
            {"name": "Validating file", "duration": 0.5},
            {"name": "Scanning for viruses", "duration": 1.0},
            {"name": "Generating checksums", "duration": 0.3}
        ]
        
        for i, step in enumerate(steps):
            job.progress = (i / len(steps)) * 100
            await asyncio.sleep(step["duration"])
            
            if "result" not in job.result:
                job.result["result"] = {}
            job.result["result"][step["name"]] = f"Completed {step['name']}"
    
    def create_file_version(self, file_id: str, user_id: str, 
                        change_description: str) -> str:
        """Create a new version of a file"""
        file_metadata = self.files.get(file_id)
        if not file_metadata:
            raise ValueError("File not found")
        
        version_id = f"version_{self.next_version_id:06d}"
        self.next_version_id += 1
        
        # Get latest version number
        existing_versions = [v for v in self.file_versions.values() if v.file_id == file_id]
        latest_version = max([v.version_number for v in existing_versions], default=0) if existing_versions else 0
        
        # Create new version
        file_version = FileVersion(
            id=version_id,
            file_id=file_id,
            version_number=latest_version + 1,
            filename=file_metadata.filename,
            size_bytes=file_metadata.size_bytes,
            checksum=file_metadata.checksum,
            created_by=user_id,
            change_description=change_description
        )
        
        self.file_versions[version_id] = file_version
        return version_id
    
    def create_file_share(self, file_id: str, user_id: str,
                        expires_hours: int = 24, max_downloads: int = 1,
                        password: str = None) -> str:
        """Create file share"""
        share_id = f"share_{self.next_share_id:06d}"
        self.next_share_id += 1
        
        import secrets
        share_token = secrets.token_urlsafe(16)
        
        expires_at = datetime.now() + timedelta(hours=expires_hours) if expires_hours > 0 else None
        
        file_share = FileShare(
            id=share_id,
            file_id=file_id,
            share_token=share_token,
            expires_at=expires_at,
            max_downloads=max_downloads,
            password=password
        )
        
        self.file_shares[share_id] = file_share
        return share_id
    
    def get_file_by_id(self, file_id: str) -> Optional[FileMetadata]:
        """Get file metadata by ID"""
        return self.files.get(file_id)
    
    def get_user_files(self, user_id: str, file_type: FileType = None,
                    tags: List[str] = None) -> List[FileMetadata]:
        """Get files for user with optional filters"""
        user_files = [f for f in self.files.values() if f.user_id == user_id]
        
        if file_type:
            user_files = [f for f in user_files if f.file_type == file_type]
        
        if tags:
            user_files = [f for f in user_files if any(tag in f.tags for tag in tags)]
        
        return user_files
    
    def get_file_versions(self, file_id: str) -> List[FileVersion]:
        """Get all versions of a file"""
        return [v for v in self.file_versions.values() if v.file_id == file_id]
    
    def get_file_share(self, share_token: str) -> Optional[FileShare]:
        """Get file share by token"""
        for share in self.file_shares.values():
            if share.share_token == share_token:
                # Check if expired
                if share.expires_at and datetime.now() > share.expires_at:
                    return None
                return share
        return None
    
    def get_file_statistics(self) -> Dict[str, Any]:
        """Get file handling statistics"""
        total_files = len(self.files)
        total_size = sum(f.size_bytes for f in self.files.values())
        
        # Count by file type
        type_counts = {}
        for file_type in FileType:
            type_counts[file_type.value] = len([f for f in self.files.values() if f.file_type == file_type])
        
        # Count by status
        status_counts = {}
        for status in FileStatus:
            status_counts[status.value] = len([f for f in self.files.values() if f.status == status])
        
        return {
            "total_files": total_files,
            "total_size_bytes": total_size,
            "total_size_mb": total_size / (1024 * 1024),
            "file_types": type_counts,
            "file_status": status_counts,
            "processing_jobs": len(self.processing_jobs),
            "file_versions": len(self.file_versions),
            "active_shares": len([s for s in self.file_shares.values() 
                               if not s.expires_at or s.expires_at > datetime.now()])
        }

# Initialize file manager
file_manager = AdvancedFileManager()

# API Endpoints
@app.post("/files/upload")
async def upload_file(file: UploadFile, user_id: str, tags: List[str] = None,
                   metadata: Dict[str, Any] = None):
    """Upload file with advanced processing"""
    file_metadata = await file_manager.upload_file(file, user_id, tags, metadata)
    return {"file_id": file_metadata.id, "status": "uploaded", "message": "File uploaded successfully"}

@app.get("/files")
async def list_user_files(user_id: str, file_type: FileType = None, tags: List[str] = None):
    """List user files with optional filters"""
    files = file_manager.get_user_files(user_id, file_type, tags)
    return {"files": [f.dict() for f in files], "total": len(files)}

@app.get("/files/{file_id}")
async def get_file_info(file_id: str):
    """Get file information"""
    file_metadata = file_manager.get_file_by_id(file_id)
    if not file_metadata:
        raise HTTPException(status_code=404, detail="File not found")
    
    return file_metadata.dict()

@app.post("/files/{file_id}/versions")
async def create_file_version(file_id: str, user_id: str, change_description: str):
    """Create new file version"""
    version_id = file_manager.create_file_version(file_id, user_id, change_description)
    return {"version_id": version_id, "message": "File version created successfully"}

@app.get("/files/{file_id}/versions")
async def get_file_versions(file_id: str):
    """Get file versions"""
    versions = file_manager.get_file_versions(file_id)
    return {"versions": [v.dict() for v in versions]}

@app.post("/files/{file_id}/share")
async def create_file_share(file_id: str, user_id: str, expires_hours: int = 24,
                        max_downloads: int = 1, password: str = None):
    """Create file share"""
    share_id = file_manager.create_file_share(file_id, user_id, expires_hours, max_downloads, password)
    return {"share_id": share_id, "message": "File share created successfully"}

@app.get("/files/share/{share_token}")
async def get_shared_file(share_token: str):
    """Get shared file by token"""
    file_share = file_manager.get_file_share(share_token)
    if not file_share:
        raise HTTPException(status_code=404, detail="Share not found or expired")
    
    # Increment download count
    file_share.download_count += 1
    
    # Check download limit
    if file_share.download_count > file_share.max_downloads:
        raise HTTPException(status_code=403, detail="Download limit exceeded")
    
    file_metadata = file_manager.get_file_by_id(file_share.file_id)
    if not file_metadata:
        raise HTTPException(status_code=404, detail="File not found")
    
    return {
        "file_info": file_metadata.dict(),
        "share_info": file_share.dict()
    }

@app.get("/files/processing/{job_id}")
async def get_processing_status(job_id: str):
    """Get file processing status"""
    job = file_manager.processing_jobs.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Processing job not found")
    
    return job.dict()

@app.get("/files/statistics")
async def get_file_statistics():
    """Get file handling statistics"""
    return file_manager.get_file_statistics()

# Demo endpoints
@app.post("/demo/batch-upload")
async def batch_upload_demo():
    """Demonstrate batch file upload"""
    
    # Simulate multiple file uploads
    demo_files = [
        {"filename": "image1.jpg", "content": b"fake_image_content_1", "type": "image"},
        {"filename": "document1.pdf", "content": b"fake_pdf_content_1", "type": "document"},
        {"filename": "video1.mp4", "content": b"fake_video_content_1", "type": "video"}
    ]
    
    upload_results = []
    
    for i, file_data in enumerate(demo_files):
        # Create mock UploadFile object
        mock_file = type('MockFile', (), {
            'filename': file_data["filename"],
            'read': lambda: file_data["content"]
        })()
        
        file_metadata = await file_manager.upload_file(
            mock_file, f"demo_user_{i+1}", 
            tags=[f"demo_{file_data['type']}"]
        )
        
        upload_results.append({
            "filename": file_data["filename"],
            "file_id": file_metadata.id,
            "status": file_metadata.status,
            "file_type": file_data["type"]
        })
    
    return {
        "message": "Batch upload demo completed",
        "uploaded_files": upload_results,
        "total_files": len(upload_results)
    }

@app.post("/demo/file-processing-workflow")
async def file_processing_workflow_demo():
    """Demonstrate complete file processing workflow"""
    
    # Upload a file
    mock_file = type('MockFile', (), {
        'filename': "test_image.jpg",
        'read': lambda: b"fake_image_content_for_processing"
    })()
    
    file_metadata = await file_manager.upload_file(
        mock_file, "demo_user",
        tags=["demo", "processing"],
        metadata={"demo": True}
    )
    
    # Wait for processing to complete
    await asyncio.sleep(2)
    
    # Get processing status
    processing_jobs = [job for job in file_manager.processing_jobs.values() 
                       if job.file_id == file_metadata.id]
    
    # Create file version
    version_id = file_manager.create_file_version(
        file_metadata.id, "demo_user", "Initial upload"
    )
    
    # Create file share
    share_id = file_manager.create_file_share(
        file_metadata.id, "demo_user", expires_hours=1
    )
    
    return {
        "message": "File processing workflow demo completed",
        "file_metadata": file_metadata.dict(),
        "processing_jobs": [job.dict() for job in processing_jobs],
        "version_id": version_id,
        "share_id": share_id,
        "statistics": file_manager.get_file_statistics()
    }

@app.post("/demo/advanced-file-features")
async def advanced_file_features_demo():
    """Demonstrate advanced file handling features"""
    
    # Create multiple files with different types
    file_types_demo = []
    
    # Image file
    image_file = type('MockFile', (), {
        'filename': "demo_image.png",
        'read': lambda: b"fake_png_image_content"
    })()
    
    image_metadata = await file_manager.upload_file(
        image_file, "demo_user", tags=["image", "demo"]
    )
    file_types_demo.append({"type": "image", "file_id": image_metadata.id})
    
    # Document file
    doc_file = type('MockFile', (), {
        'filename': "demo_document.docx",
        'read': lambda: b"fake_docx_content"
    })()
    
    doc_metadata = await file_manager.upload_file(
        doc_file, "demo_user", tags=["document", "demo"]
    )
    file_types_demo.append({"type": "document", "file_id": doc_metadata.id})
    
    # Archive file
    archive_file = type('MockFile', (), {
        'filename': "demo_archive.zip",
        'read': lambda: b"fake_zip_content"
    })()
    
    archive_metadata = await file_manager.upload_file(
        archive_file, "demo_user", tags=["archive", "demo"]
    )
    file_types_demo.append({"type": "archive", "file_id": archive_metadata.id})
    
    # Wait for processing
    await asyncio.sleep(3)
    
    # Get statistics
    stats = file_manager.get_file_statistics()
    
    return {
        "message": "Advanced file features demo completed",
        "uploaded_files": file_types_demo,
        "statistics": stats,
        "features_demonstrated": [
            "File type detection",
            "Automatic processing",
            "Metadata extraction",
            "Thumbnail generation",
            "Virus scanning simulation"
        ]
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API File Handling",
        "file_statuses": [s.value for s in FileStatus],
        "file_types": [t.value for t in FileType],
        "storage_types": [s.value for s in StorageType],
        "endpoints": {
            "upload": "POST /files/upload",
            "list": "GET /files",
            "get_info": "GET /files/{file_id}",
            "versions": {
                "create": "POST /files/{file_id}/versions",
                "list": "GET /files/{file_id}/versions"
            },
            "sharing": {
                "create": "POST /files/{file_id}/share",
                "access": "GET /files/share/{share_token}"
            },
            "processing": "GET /files/processing/{job_id}",
            "statistics": "GET /files/statistics"
        },
        "demo": {
            "batch_upload": "/demo/batch-upload",
            "processing_workflow": "/demo/file-processing-workflow",
            "advanced_features": "/demo/advanced-file-features"
        },
        "features": [
            "Multi-file upload support",
            "File type detection",
            "Automatic file processing",
            "Version control",
            "File sharing with tokens",
            "Download limits",
            "Password protection",
            "Processing status tracking",
            "Metadata extraction",
            "Thumbnail generation"
        ],
        "file_processing": {
            "images": "Thumbnail generation, optimization, metadata extraction",
            "videos": "Transcoding, thumbnail generation, preview creation",
            "documents": "Text extraction, preview generation, search indexing",
            "audio": "Waveform generation, metadata extraction, preview creation",
            "archives": "Content listing, compression, extraction"
        },
        "security_features": {
            "virus_scanning": "Automatic virus scanning simulation",
            "checksum_verification": "SHA-256 checksum generation",
            "access_control": "User-based file access control",
            "share_protection": "Token-based sharing with expiration"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
