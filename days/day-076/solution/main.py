"""
Day 076 Solution: Advanced API WebSocket Integration
Demonstrates sophisticated WebSocket patterns and real-time communication.
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio
import json

app = FastAPI(
    title="Advanced API WebSocket Integration",
    description="Sophisticated WebSocket patterns and real-time communication demonstration",
    version="1.0.0"
)

# Enums
class WebSocketType(str, Enum):
    CHAT = "chat"
    NOTIFICATION = "notification"
    COLLABORATION = "collaboration"
    STREAMING = "streaming"
    MONITORING = "monitoring"

class MessageType(str, Enum):
    JOIN = "join"
    LEAVE = "leave"
    MESSAGE = "message"
    HEARTBEAT = "heartbeat"
    ERROR = "error"

# Models
class WebSocketConnection(BaseModel):
    id: str
    user_id: str
    room_id: str
    websocket_type: WebSocketType
    connected_at: datetime = Field(default_factory=datetime.now)
    last_activity: datetime = Field(default_factory=datetime.now)
    is_active: bool = True

class WebSocketMessage(BaseModel):
    id: str
    connection_id: str
    message_type: MessageType
    content: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.now)

class WebSocketRoom(BaseModel):
    id: str
    name: str
    description: str
    websocket_type: WebSocketType
    max_connections: int = 100
    current_connections: int = 0
    created_at: datetime = Field(default_factory=datetime.now)

# WebSocket Manager
class WebSocketManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.connection_info: Dict[str, WebSocketConnection] = {}
        self.rooms: Dict[str, WebSocketRoom] = {}
        self.room_connections: Dict[str, List[str]] = {}
        self.messages: List[WebSocketMessage] = []
        self.next_connection_id = 1
        self.next_message_id = 1
        self.next_room_id = 1
        
        # Initialize default rooms
        self._initialize_default_rooms()
    
    def _initialize_default_rooms(self):
        """Initialize default WebSocket rooms"""
        default_rooms = [
            {
                "name": "General Chat",
                "description": "General chat room for all users",
                "websocket_type": WebSocketType.CHAT,
                "max_connections": 100
            },
            {
                "name": "Notifications",
                "description": "Real-time notifications",
                "websocket_type": WebSocketType.NOTIFICATION,
                "max_connections": 50
            },
            {
                "name": "Collaboration",
                "description": "Real-time collaboration space",
                "websocket_type": WebSocketType.COLLABORATION,
                "max_connections": 20
            }
        ]
        
        for room_data in default_rooms:
            self.create_room(**room_data)
    
    def create_room(self, name: str, description: str, websocket_type: WebSocketType,
                   max_connections: int = 100) -> str:
        """Create a WebSocket room"""
        room_id = f"room_{self.next_room_id:06d}"
        self.next_room_id += 1
        
        room = WebSocketRoom(
            id=room_id,
            name=name,
            description=description,
            websocket_type=websocket_type,
            max_connections=max_connections
        )
        
        self.rooms[room_id] = room
        self.room_connections[room_id] = []
        
        return room_id
    
    async def connect(self, websocket: WebSocket, user_id: str, room_id: str,
                    websocket_type: WebSocketType) -> str:
        """Connect a WebSocket client"""
        await websocket.accept()
        
        connection_id = f"conn_{self.next_connection_id:06d}"
        self.next_connection_id += 1
        
        # Store connection
        self.active_connections[connection_id] = websocket
        
        # Store connection info
        connection_info = WebSocketConnection(
            id=connection_id,
            user_id=user_id,
            room_id=room_id,
            websocket_type=websocket_type
        )
        
        self.connection_info[connection_id] = connection_info
        
        # Add to room
        if room_id in self.room_connections:
            self.room_connections[room_id].append(connection_id)
            
            # Update room connection count
            room = self.rooms.get(room_id)
            if room:
                room.current_connections = len(self.room_connections[room_id])
        
        # Send welcome message
        await self.send_message(connection_id, MessageType.JOIN, {
            "message": f"Connected to {self.rooms[room_id].name}",
            "user_id": user_id,
            "room_id": room_id
        })
        
        # Notify other users
        await self.broadcast_to_room(room_id, MessageType.MESSAGE, {
            "type": "user_joined",
            "user_id": user_id,
            "message": f"User {user_id} joined the room"
        }, exclude_connection=connection_id)
        
        return connection_id
    
    async def disconnect(self, connection_id: str):
        """Disconnect a WebSocket client"""
        if connection_id not in self.active_connections:
            return
        
        connection_info = self.connection_info.get(connection_id)
        if connection_info:
            # Remove from room
            room_id = connection_info.room_id
            if room_id in self.room_connections:
                self.room_connections[room_id].remove(connection_id)
                
                # Update room connection count
                room = self.rooms.get(room_id)
                if room:
                    room.current_connections = len(self.room_connections[room_id])
                
                # Notify other users
                await self.broadcast_to_room(room_id, MessageType.MESSAGE, {
                    "type": "user_left",
                    "user_id": connection_info.user_id,
                    "message": f"User {connection_info.user_id} left the room"
                }, exclude_connection=connection_id)
        
        # Remove connection
        del self.active_connections[connection_id]
        
        if connection_id in self.connection_info:
            del self.connection_info[connection_id]
    
    async def send_message(self, connection_id: str, message_type: MessageType,
                          content: Dict[str, Any]):
        """Send message to specific connection"""
        if connection_id not in self.active_connections:
            return
        
        websocket = self.active_connections[connection_id]
        
        message = WebSocketMessage(
            id=f"msg_{self.next_message_id:06d}",
            connection_id=connection_id,
            message_type=message_type,
            content=content
        )
        
        self.next_message_id += 1
        self.messages.append(message)
        
        try:
            await websocket.send_text(json.dumps({
                "type": message_type.value,
                "content": content,
                "timestamp": message.timestamp.isoformat()
            }))
        except:
            # Connection might be closed
            await self.disconnect(connection_id)
    
    async def broadcast_to_room(self, room_id: str, message_type: MessageType,
                             content: Dict[str, Any], exclude_connection: str = None):
        """Broadcast message to all connections in a room"""
        if room_id not in self.room_connections:
            return
        
        connection_ids = self.room_connections[room_id]
        
        for connection_id in connection_ids:
            if connection_id != exclude_connection:
                await self.send_message(connection_id, message_type, content)
    
    async def send_heartbeat(self, connection_id: str):
        """Send heartbeat to connection"""
        await self.send_message(connection_id, MessageType.HEARTBEAT, {
            "timestamp": datetime.now().isoformat()
        })
    
    async def start_heartbeat_loop(self):
        """Start heartbeat loop for all connections"""
        while True:
            for connection_id in list(self.active_connections.keys()):
                await self.send_heartbeat(connection_id)
            
            await asyncio.sleep(30)  # Send heartbeat every 30 seconds
    
    def get_room_info(self, room_id: str) -> Optional[Dict[str, Any]]:
        """Get room information"""
        room = self.rooms.get(room_id)
        if not room:
            return None
        
        # Get connected users
        connected_users = []
        if room_id in self.room_connections:
            for connection_id in self.room_connections[room_id]:
                connection_info = self.connection_info.get(connection_id)
                if connection_info:
                    connected_users.append({
                        "connection_id": connection_id,
                        "user_id": connection_info.user_id,
                        "connected_at": connection_info.connected_at.isoformat()
                    })
        
        return {
            "room": room.dict(),
            "connected_users": connected_users,
            "total_connections": len(connected_users)
        }
    
    def get_connection_stats(self) -> Dict[str, Any]:
        """Get connection statistics"""
        total_connections = len(self.active_connections)
        
        # Connection type distribution
        type_counts = {}
        for connection_info in self.connection_info.values():
            ws_type = connection_info.websocket_type.value
            type_counts[ws_type] = type_counts.get(ws_type, 0) + 1
        
        # Room distribution
        room_counts = {}
        for room_id, connections in self.room_connections.items():
            room = self.rooms.get(room_id)
            room_name = room.name if room else room_id
            room_counts[room_name] = len(connections)
        
        return {
            "total_connections": total_connections,
            "connection_type_distribution": type_counts,
            "room_distribution": room_counts,
            "total_rooms": len(self.rooms),
            "total_messages": len(self.messages)
        }

# Initialize WebSocket manager
ws_manager = WebSocketManager()

# Start heartbeat loop
@app.on_event("startup")
async def startup_event():
    asyncio.create_task(ws_manager.start_heartbeat_loop())

# WebSocket endpoints
@app.websocket("/ws/{room_id}/{user_id}")
async def websocket_endpoint(websocket: WebSocket, room_id: str, user_id: str):
    """Main WebSocket endpoint"""
    room = ws_manager.rooms.get(room_id)
    if not room:
        await websocket.close(code=4004, reason="Room not found")
        return
    
    if room.current_connections >= room.max_connections:
        await websocket.close(code=4003, reason="Room is full")
        return
    
    connection_id = await ws_manager.connect(websocket, user_id, room_id, room.websocket_type)
    
    try:
        while True:
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            message_type = MessageType(message_data.get("type", "message"))
            content = message_data.get("content", {})
            
            await ws_manager.send_message(connection_id, message_type, content)
            
            # Broadcast to room if it's a regular message
            if message_type == MessageType.MESSAGE:
                await ws_manager.broadcast_to_room(room_id, MessageType.MESSAGE, {
                    "type": "user_message",
                    "user_id": user_id,
                    "content": content
                }, exclude_connection=connection_id)
    
    except WebSocketDisconnect:
        await ws_manager.disconnect(connection_id)

# REST API endpoints for WebSocket management
@app.post("/ws/rooms")
async def create_room(name: str, description: str, websocket_type: WebSocketType,
                   max_connections: int = 100):
    """Create a WebSocket room"""
    room_id = ws_manager.create_room(name, description, websocket_type, max_connections)
    return {"room_id": room_id, "message": "Room created successfully"}

@app.get("/ws/rooms")
async def list_rooms():
    """List all WebSocket rooms"""
    return {"rooms": [room.dict() for room in ws_manager.rooms.values()]}

@app.get("/ws/rooms/{room_id}")
async def get_room_info(room_id: str):
    """Get room information"""
    room_info = ws_manager.get_room_info(room_id)
    if not room_info:
        raise HTTPException(status_code=404, detail="Room not found")
    
    return room_info

@app.get("/ws/stats")
async def get_websocket_stats():
    """Get WebSocket statistics"""
    return ws_manager.get_connection_stats()

# Demo endpoints
@app.post("/demo/chat-simulation")
async def chat_simulation():
    """Simulate chat room activity"""
    
    # Get general chat room
    general_room = None
    for room in ws_manager.rooms.values():
        if room.websocket_type == WebSocketType.CHAT:
            general_room = room
            break
    
    if not general_room:
        return {"error": "No chat room found"}
    
    # Simulate chat messages
    chat_messages = [
        {"user_id": "user_1", "content": "Hello everyone!"},
        {"user_id": "user_2", "content": "Hi there!"},
        {"user_id": "user_1", "content": "How is everyone doing?"},
        {"user_id": "user_3", "content": "Great! Thanks for asking"},
        {"user_id": "user_2", "content": "Welcome to the chat room!"}
    ]
    
    simulated_messages = []
    for msg in chat_messages:
        await ws_manager.broadcast_to_room(general_room.id, MessageType.MESSAGE, {
            "type": "user_message",
            "user_id": msg["user_id"],
            "content": msg["content"]
        })
        
        simulated_messages.append({
            "user_id": msg["user_id"],
            "content": msg["content"],
            "timestamp": datetime.now().isoformat()
        })
        
        await asyncio.sleep(0.5)  # Simulate delay
    
    return {
        "message": "Chat simulation completed",
        "room_id": general_room.id,
        "room_name": general_room.name,
        "simulated_messages": simulated_messages,
        "total_messages": len(simulated_messages)
    }

@app.post("/demo/notification-broadcast")
async def notification_broadcast():
    """Simulate notification broadcasting"""
    
    # Get notification room
    notification_room = None
    for room in ws_manager.rooms.values():
        if room.websocket_type == WebSocketType.NOTIFICATION:
            notification_room = room
            break
    
    if not notification_room:
        return {"error": "No notification room found"}
    
    # Simulate different types of notifications
    notifications = [
        {
            "type": "system_notification",
            "title": "System Maintenance",
            "message": "System will be under maintenance at 2:00 AM",
            "priority": "high"
        },
        {
            "type": "user_notification",
            "title": "New Message",
            "message": "You have received a new message",
            "priority": "medium"
        },
        {
            "type": "alert_notification",
            "title": "Security Alert",
            "message": "Unusual login activity detected",
            "priority": "critical"
        }
    ]
    
    broadcast_notifications = []
    for notification in notifications:
        await ws_manager.broadcast_to_room(notification_room.id, MessageType.MESSAGE, {
            "type": "notification",
            "notification": notification
        })
        
        broadcast_notifications.append({
            "notification": notification,
            "timestamp": datetime.now().isoformat()
        })
        
        await asyncio.sleep(1)  # Simulate delay
    
    return {
        "message": "Notification broadcast completed",
        "room_id": notification_room.id,
        "room_name": notification_room.name,
        "broadcast_notifications": broadcast_notifications,
        "total_notifications": len(broadcast_notifications)
    }

@app.post("/demo/collaboration-session")
async def collaboration_session():
    """Simulate real-time collaboration"""
    
    # Get collaboration room
    collab_room = None
    for room in ws_manager.rooms.values():
        if room.websocket_type == WebSocketType.COLLABORATION:
            collab_room = room
            break
    
    if not collab_room:
        return {"error": "No collaboration room found"}
    
    # Simulate collaboration events
    collaboration_events = [
        {
            "type": "document_edit",
            "user_id": "user_1",
            "document_id": "doc_123",
            "changes": {"position": 0, "text": "Hello", "operation": "insert"}
        },
        {
            "type": "cursor_move",
            "user_id": "user_2",
            "document_id": "doc_123",
            "position": 5
        },
        {
            "type": "document_edit",
            "user_id": "user_1",
            "document_id": "doc_123",
            "changes": {"position": 5, "text": " World", "operation": "insert"}
        },
        {
            "type": "user_typing",
            "user_id": "user_2",
            "document_id": "doc_123",
            "is_typing": True
        },
        {
            "type": "document_save",
            "user_id": "user_1",
            "document_id": "doc_123",
            "version": 2
        }
    ]
    
    collaboration_log = []
    for event in collaboration_events:
        await ws_manager.broadcast_to_room(collab_room.id, MessageType.MESSAGE, {
            "type": "collaboration_event",
            "event": event
        })
        
        collaboration_log.append({
            "event": event,
            "timestamp": datetime.now().isoformat()
        })
        
        await asyncio.sleep(0.3)  # Simulate real-time delay
    
    return {
        "message": "Collaboration session simulation completed",
        "room_id": collab_room.id,
        "room_name": collab_room.name,
        "collaboration_events": collaboration_log,
        "total_events": len(collaboration_events)
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API WebSocket Integration",
        "websocket_types": [t.value for t in WebSocketType],
        "message_types": [t.value for t in MessageType],
        "endpoints": {
            "websocket": {
                "connect": "WS /ws/{room_id}/{user_id}"
            },
            "rooms": {
                "create": "POST /ws/rooms",
                "list": "GET /ws/rooms",
                "get_info": "GET /ws/rooms/{room_id}"
            },
            "stats": "GET /ws/stats"
        },
        "demo": {
            "chat_simulation": "/demo/chat-simulation",
            "notification_broadcast": "/demo/notification-broadcast",
            "collaboration_session": "/demo/collaboration-session"
        },
        "features": [
            "Real-time bidirectional communication",
            "Room-based connections",
            "Message broadcasting",
            "Heartbeat mechanism",
            "Connection management",
            "Type-based rooms",
            "User presence tracking",
            "Message history"
        ],
        "websocket_patterns": {
            "chat_rooms": "Real-time messaging",
            "notifications": "Push notifications",
            "collaboration": "Real-time document editing",
            "streaming": "Live data streams",
            "monitoring": "Real-time system monitoring"
        },
        "connection_management": {
            "connection_pooling": "Efficient connection handling",
            "room_management": "Organized connection groups",
            "heartbeat_system": "Connection health monitoring",
            "graceful_disconnect": "Clean connection termination"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
