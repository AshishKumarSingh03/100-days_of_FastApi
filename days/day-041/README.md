# Day 041 - File Streaming & Downloads

🎯 **Objective**
Master file streaming for large files and implement secure download endpoints.

📚 **Concepts Covered**
- StreamingResponse for large files
- Chunked transfers
- Download progress
- Secure file access
- Content-Disposition headers
- Range requests for resumable downloads

## Implementation

```python
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse, FileResponse
import aiofiles

app = FastAPI()

# Stream large files
@app.get("/download/{file_id}")
async def download_file(file_id: str):
    file_path = f"uploads/{file_id}"
    
    async def iterfile():
        async with aiofiles.open(file_path, mode="rb") as file:
            while chunk := await file.read(8192):
                yield chunk
    
    return StreamingResponse(
        iterfile(),
        media_type="application/octet-stream",
        headers={
            "Content-Disposition": f"attachment; filename={file_id}"
        }
    )

# Direct file response (smaller files)
@app.get("/view/{file_id}")
async def view_file(file_id: str):
    return FileResponse(f"uploads/{file_id}")
```

🔍 **Real-World Context**
Video streaming, large dataset downloads, report generation, backup exports
