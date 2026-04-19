# Day 040 - File Upload Handling

🎯 **Objective**
Implement robust file upload functionality with validation, storage, and security.

📚 **Concepts Covered**
- Form data with files
- File type validation
- Size limits
- Storage strategies (local, S3, cloud)
- Security considerations
- Progress tracking

🧠 **Theory**

## Implementation

```python
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
import aiofiles
import uuid

app = FastAPI()

@app.post("/upload/")
async def upload_file(file: UploadFile = File(...)):
    # Validate file type
    allowed_types = ["image/jpeg", "image/png", "application/pdf"]
    if file.content_type not in allowed_types:
        raise HTTPException(400, "Invalid file type")
    
    # Validate size (e.g., max 10MB)
    content = await file.read()
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(400, "File too large")
    
    # Generate unique filename
    file_extension = file.filename.split(".")[-1]
    unique_filename = f"{uuid.uuid4()}.{file_extension}"
    
    # Save file
    async with aiofiles.open(f"uploads/{unique_filename}", "wb") as out_file:
        await out_file.write(content)
    
    return {
        "filename": unique_filename,
        "original_name": file.filename,
        "content_type": file.content_type,
        "size": len(content)
    }
```

🔍 **Real-World Context**
Profile pictures, document uploads, media libraries, file sharing platforms
