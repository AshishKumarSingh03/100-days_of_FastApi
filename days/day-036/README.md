# Day 036 - Background Tasks in FastAPI

🎯 **Objective**
Learn to execute background operations after returning responses to improve API responsiveness.

📚 **Concepts Covered**
- BackgroundTasks dependency
- Fire-and-forget pattern
- Email sending use case
- Task queue basics
- Error handling in background tasks
- Limitations and alternatives

## Implementation

```python
from fastapi import BackgroundTasks
import smtplib
from email.mime.text import MIMEText

def send_email(email: str, message: str):
    """Blocking operation - runs in background"""
    smtp = smtplib.SMTP("smtp.example.com")
    msg = MIMEText(message)
    msg["Subject"] = "Welcome!"
    msg["From"] = "noreply@example.com"
    msg["To"] = email
    smtp.send_message(msg)
    smtp.quit()

@app.post("/register")
async def register(
    user: UserCreate,
    background_tasks: BackgroundTasks
):
    # Create user in DB
    new_user = await create_user(user)
    
    # Send email AFTER response is returned
    background_tasks.add_task(
        send_email, 
        email=new_user.email,
        message=f"Welcome {new_user.name}!"
    )
    
    return {"message": "User registered", "user_id": new_user.id}
```

## Multiple Background Tasks

```python
@app.post("/bulk-operation")
async def bulk_operation(
    background_tasks: BackgroundTasks,
    data: BulkData
):
    # Process immediately
    result = process_data(data)
    
    # Queue multiple background tasks
    background_tasks.add_task(log_operation, data)
    background_tasks.add_task(send_notification, data.user_id)
    background_tasks.add_task(update_cache, data.id)
    background_tasks.add_task(cleanup_temp_files)
    
    return result
```

🔍 **Real-World Context**
Use cases: Email notifications, analytics tracking, cache invalidation, webhook delivery, log processing
