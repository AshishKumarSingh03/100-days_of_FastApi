"""
Day 022 Solution: WebSocket Real-time Communication
Demonstrates WebSocket implementation for real-time features.
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum
import json
import asyncio
import uuid

app = FastAPI(
    title="WebSocket Real-time Communication",
    description="Real-time chat and notifications with WebSockets",
    version="1.0.0"
)

# Enums
class MessageType(str, Enum):
    CHAT = "chat"
    NOTIFICATION = "notification"
    SYSTEM = "system"
    USER_STATUS = "user_status"
    TYPING = "typing"

class UserStatus(str, Enum):
    ONLINE = "online"
    OFFLINE = "offline"
    AWAY = "away"
    BUSY = "busy"

# Models
class ChatMessage(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    type: MessageType = MessageType.CHAT
    user: str
    message: str
    room: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class NotificationMessage(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    type: MessageType = MessageType.NOTIFICATION
    title: str
    message: str
    target_user: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class UserStatusMessage(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    type: MessageType = MessageType.USER_STATUS
    user: str
    status: UserStatus
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class TypingMessage(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    type: MessageType = MessageType.TYPING
    user: str
    room: str
    is_typing: bool
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class SystemMessage(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    type: MessageType = MessageType.SYSTEM
    message: str
    room: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

# WebSocket Connection Manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.user_rooms: Dict[str, List[str]] = {}
        self.room_users: Dict[str, List[str]] = {}
        self.user_status: Dict[str, UserStatus] = {}
        self.message_history: Dict[str, List[Dict]] = {}
        self.typing_users: Dict[str, List[str]] = {}
    
    async def connect(self, websocket: WebSocket, user: str):
        """Accept WebSocket connection and register user"""
        await websocket.accept()
        
        # Disconnect existing connection if any
        if user in self.active_connections:
            await self.disconnect(user)
        
        self.active_connections[user] = websocket
        self.user_status[user] = UserStatus.ONLINE
        
        # Send welcome message
        welcome_msg = SystemMessage(
            message=f"Welcome {user}! You are now connected."
        )
        await self.send_personal_message(welcome_msg.dict(), user)
        
        # Broadcast user status
        status_msg = UserStatusMessage(user=user, status=UserStatus.ONLINE)
        await self.broadcast_message(status_msg.dict())
        
        # Send message history if user joins a room
        if user in self.user_rooms:
            for room in self.user_rooms[user]:
                if room in self.message_history:
                    for msg in self.message_history[room][-10:]:  # Last 10 messages
                        await self.send_personal_message(msg, user)
    
    async def disconnect(self, user: str):
        """Disconnect user and clean up"""
        if user in self.active_connections:
            del self.active_connections[user]
        
        # Update status
        if user in self.user_status:
            self.user_status[user] = UserStatus.OFFLINE
        
        # Remove from rooms
        if user in self.user_rooms:
            for room in self.user_rooms[user]:
                if room in self.room_users:
                    self.room_users[room] = [
                        u for u in self.room_users[room] if u != user
                    ]
                    if not self.room_users[room]:
                        del self.room_users[room]
            
            del self.user_rooms[user]
        
        # Remove from typing
        for room in self.typing_users:
            self.typing_users[room] = [
                u for u in self.typing_users[room] if u != user
            ]
        
        # Broadcast offline status
        status_msg = UserStatusMessage(user=user, status=UserStatus.OFFLINE)
        await self.broadcast_message(status_msg.dict())
    
    async def join_room(self, user: str, room: str):
        """Join user to a room"""
        if user not in self.user_rooms:
            self.user_rooms[user] = []
        
        if room not in self.user_rooms[user]:
            self.user_rooms[user].append(room)
        
        if room not in self.room_users:
            self.room_users[room] = []
        
        if user not in self.room_users[room]:
            self.room_users[room].append(user)
        
        # Initialize message history
        if room not in self.message_history:
            self.message_history[room] = []
        
        # Initialize typing users
        if room not in self.typing_users:
            self.typing_users[room] = []
        
        # Send system message
        system_msg = SystemMessage(
            message=f"{user} joined the room",
            room=room
        )
        await self.broadcast_to_room(system_msg.dict(), room)
    
    async def leave_room(self, user: str, room: str):
        """Remove user from a room"""
        if user in self.user_rooms and room in self.user_rooms[user]:
            self.user_rooms[user].remove(room)
        
        if room in self.room_users and user in self.room_users[room]:
            self.room_users[room].remove(user)
            if not self.room_users[room]:
                del self.room_users[room]
        
        # Remove from typing
        if room in self.typing_users and user in self.typing_users[room]:
            self.typing_users[room].remove(user)
        
        # Send system message
        system_msg = SystemMessage(
            message=f"{user} left the room",
            room=room
        )
        await self.broadcast_to_room(system_msg.dict(), room)
    
    async def send_personal_message(self, message: Dict[str, Any], user: str):
        """Send message to specific user"""
        if user in self.active_connections:
            websocket = self.active_connections[user]
            try:
                await websocket.send_text(json.dumps(message))
            except:
                # Connection lost, remove user
                await self.disconnect(user)
    
    async def broadcast_message(self, message: Dict[str, Any]):
        """Broadcast message to all connected users"""
        disconnected_users = []
        
        for user, websocket in self.active_connections.items():
            try:
                await websocket.send_text(json.dumps(message))
            except:
                disconnected_users.append(user)
        
        # Clean up disconnected users
        for user in disconnected_users:
            await self.disconnect(user)
    
    async def broadcast_to_room(self, message: Dict[str, Any], room: str):
        """Broadcast message to specific room"""
        if room not in self.room_users:
            return
        
        disconnected_users = []
        
        for user in self.room_users[room]:
            if user in self.active_connections:
                websocket = self.active_connections[user]
                try:
                    await websocket.send_text(json.dumps(message))
                except:
                    disconnected_users.append(user)
        
        # Clean up disconnected users
        for user in disconnected_users:
            await self.disconnect(user)
    
    async def handle_chat_message(self, message: ChatMessage):
        """Handle chat message"""
        # Add to message history
        if message.room not in self.message_history:
            self.message_history[message.room] = []
        
        self.message_history[message.room].append(message.dict())
        
        # Keep only last 100 messages
        if len(self.message_history[message.room]) > 100:
            self.message_history[message.room] = self.message_history[message.room][-100:]
        
        # Broadcast to room
        await self.broadcast_to_room(message.dict(), message.room)
    
    async def handle_notification(self, notification: NotificationMessage):
        """Handle notification message"""
        if notification.target_user:
            # Send to specific user
            await self.send_personal_message(notification.dict(), notification.target_user)
        else:
            # Broadcast to all
            await self.broadcast_message(notification.dict())
    
    async def handle_user_status(self, status_msg: UserStatusMessage):
        """Handle user status change"""
        self.user_status[status_msg.user] = status_msg.status
        await self.broadcast_message(status_msg.dict())
    
    async def handle_typing(self, typing_msg: TypingMessage):
        """Handle typing indicator"""
        room = typing_msg.room
        user = typing_msg.user
        
        if room not in self.typing_users:
            self.typing_users[room] = []
        
        if typing_msg.is_typing and user not in self.typing_users[room]:
            self.typing_users[room].append(user)
        elif not typing_msg.is_typing and user in self.typing_users[room]:
            self.typing_users[room].remove(user)
        
        # Broadcast to room
        await self.broadcast_to_room(typing_msg.dict(), room)
    
    def get_connected_users(self) -> List[str]:
        """Get list of connected users"""
        return list(self.active_connections.keys())
    
    def get_room_users(self, room: str) -> List[str]:
        """Get users in a specific room"""
        return self.room_users.get(room, [])
    
    def get_user_status(self, user: str) -> Optional[UserStatus]:
        """Get user status"""
        return self.user_status.get(user)
    
    def get_all_user_status(self) -> Dict[str, UserStatus]:
        """Get all user statuses"""
        return self.user_status.copy()

# Initialize connection manager
manager = ConnectionManager()

# WebSocket endpoint
@app.websocket("/ws/{user}")
async def websocket_endpoint(websocket: WebSocket, user: str):
    """WebSocket endpoint for real-time communication"""
    await manager.connect(websocket, user)
    
    try:
        while True:
            # Receive message
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            # Handle different message types
            message_type = message_data.get("type")
            
            if message_type == MessageType.CHAT:
                chat_msg = ChatMessage(**message_data)
                await manager.handle_chat_message(chat_msg)
            
            elif message_type == MessageType.NOTIFICATION:
                notification = NotificationMessage(**message_data)
                await manager.handle_notification(notification)
            
            elif message_type == MessageType.USER_STATUS:
                status_msg = UserStatusMessage(**message_data)
                await manager.handle_user_status(status_msg)
            
            elif message_type == MessageType.TYPING:
                typing_msg = TypingMessage(**message_data)
                await manager.handle_typing(typing_msg)
            
            # Handle room commands
            elif message_data.get("command") == "join_room":
                room = message_data.get("room")
                if room:
                    await manager.join_room(user, room)
            
            elif message_data.get("command") == "leave_room":
                room = message_data.get("room")
                if room:
                    await manager.leave_room(user, room)
    
    except WebSocketDisconnect:
        await manager.disconnect(user)

# HTTP API endpoints for additional functionality
@app.get("/users/connected")
async def get_connected_users():
    """Get list of connected users"""
    users = []
    for user in manager.get_connected_users():
        status = manager.get_user_status(user)
        users.append({
            "username": user,
            "status": status.value if status else "unknown"
        })
    
    return {"users": users}

@app.get("/rooms/{room}/users")
async def get_room_users(room: str):
    """Get users in a specific room"""
    users = []
    for user in manager.get_room_users(room):
        status = manager.get_user_status(user)
        users.append({
            "username": user,
            "status": status.value if status else "unknown"
        })
    
    return {"room": room, "users": users}

@app.get("/rooms/{room}/history")
async def get_room_history(room: str, limit: int = 50):
    """Get message history for a room"""
    if room not in manager.message_history:
        return {"room": room, "messages": []}
    
    messages = manager.message_history[room][-limit:]
    return {"room": room, "messages": messages}

@app.post("/notifications/send")
async def send_notification(notification: NotificationMessage):
    """Send notification to user or all users"""
    await manager.handle_notification(notification)
    return {"message": "Notification sent", "notification_id": notification.id}

@app.post("/rooms/{room}/broadcast")
async def broadcast_to_room(room: str, message: str):
    """Broadcast message to room"""
    chat_msg = ChatMessage(
        user="system",
        message=message,
        room=room
    )
    await manager.handle_chat_message(chat_msg)
    return {"message": "Message broadcasted to room", "room": room}

# Demo endpoints
@app.post("/demo/create-sample-activity")
async def create_sample_activity():
    """Create sample activity for demonstration"""
    
    # Create some sample rooms with activity
    sample_rooms = ["general", "random", "tech-talk"]
    
    # Send some sample messages
    sample_messages = [
        {"room": "general", "user": "alice", "message": "Hello everyone!"},
        {"room": "general", "user": "bob", "message": "Hi Alice! How are you?"},
        {"room": "random", "user": "charlie", "message": "Random thoughts here..."},
        {"room": "tech-talk", "user": "dave", "message": "FastAPI is awesome!"},
        {"room": "tech-talk", "user": "eve", "message": "I love WebSockets!"}
    ]
    
    created_messages = []
    for msg_data in sample_messages:
        chat_msg = ChatMessage(**msg_data)
        await manager.handle_chat_message(chat_msg)
        created_messages.append(chat_msg.id)
    
    # Send a notification
    notification = NotificationMessage(
        title="Welcome!",
        message="This is a sample notification"
    )
    await manager.handle_notification(notification)
    
    return {
        "message": "Sample activity created",
        "rooms": sample_rooms,
        "messages_created": len(created_messages),
        "notification_sent": True
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "WebSocket Real-time Communication",
        "features": [
            "Real-time chat",
            "User status tracking",
            "Room-based communication",
            "Typing indicators",
            "Message history",
            "Notifications"
        ],
        "websocket_endpoint": "/ws/{user}",
        "http_endpoints": {
            "connected_users": "/users/connected",
            "room_users": "/rooms/{room}/users",
            "room_history": "/rooms/{room}/history",
            "send_notification": "/notifications/send",
            "broadcast_room": "/rooms/{room}/broadcast"
        },
        "demo": "/demo/create-sample-activity",
        "message_types": [t.value for t in MessageType],
        "user_statuses": [s.value for s in UserStatus],
        "usage": {
            "connect": "WebSocket: ws://localhost:8000/ws/{username}",
            "join_room": '{"command": "join_room", "room": "room_name"}',
            "send_message": '{"type": "chat", "user": "username", "message": "Hello!", "room": "general"}',
            "typing": '{"type": "typing", "user": "username", "room": "general", "is_typing": true}'
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
