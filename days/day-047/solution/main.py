"""
Day 047 Solution: Advanced WebSocket Patterns
Demonstrates advanced WebSocket patterns and real-time communication.
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio
import json
import uuid

app = FastAPI(
    title="Advanced WebSocket Patterns",
    description="Advanced WebSocket patterns and real-time communication demonstration",
    version="1.0.0"
)

# Enums
class MessageType(str, Enum):
    JOIN = "join"
    LEAVE = "leave"
    MESSAGE = "message"
    TYPING = "typing"
    SYSTEM = "system"
    HEARTBEAT = "heartbeat"
    BROADCAST = "broadcast"

class RoomType(str, Enum):
    PUBLIC = "public"
    PRIVATE = "private"
    DIRECT = "direct"

# Models
class WebSocketMessage(BaseModel):
    type: MessageType
    data: Dict[str, Any]
    room_id: Optional[str] = None
    user_id: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)
    message_id: str = Field(default_factory=lambda: str(uuid.uuid4()))

class User(BaseModel):
    id: str
    username: str
    email: Optional[str] = None
    is_online: bool = False
    last_seen: datetime = Field(default_factory=datetime.now)
    rooms: List[str] = []

class Room(BaseModel):
    id: str
    name: str
    type: RoomType
    description: Optional[str] = None
    max_users: int = 100
    created_at: datetime = Field(default_factory=datetime.now)
    users: List[str] = []
    is_private: bool = False
    password: Optional[str] = None

class Connection(BaseModel):
    websocket: WebSocket
    user_id: str
    room_id: Optional[str] = None
    connected_at: datetime = Field(default_factory=datetime.now)
    last_ping: datetime = Field(default_factory=datetime.now)

# Connection Manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, Connection] = {}
        self.user_connections: Dict[str, List[str]] = {}
        self.room_connections: Dict[str, List[str]] = {}
        self.users = {}
        self.rooms = {}
        self.message_history: Dict[str, List[WebSocketMessage]] = {}
    
    async def connect(self, websocket: WebSocket, user_id: str, username: str):
        """Accept WebSocket connection"""
        await websocket.accept()
        
        connection_id = str(uuid.uuid4())
        connection = Connection(
            websocket=websocket,
            user_id=user_id,
            connected_at=datetime.now()
        )
        
        self.active_connections[connection_id] = connection
        
        if user_id not in self.user_connections:
            self.user_connections[user_id] = []
        self.user_connections[user_id].append(connection_id)
        
        # Create or update user
        if user_id not in self.users:
            self.users[user_id] = User(id=user_id, username=username)
        
        self.users[user_id].is_online = True
        self.users[user_id].last_seen = datetime.now()
        
        return connection_id
    
    def disconnect(self, connection_id: str):
        """Disconnect WebSocket"""
        if connection_id not in self.active_connections:
            return
        
        connection = self.active_connections[connection_id]
        user_id = connection.user_id
        room_id = connection.room_id
        
        # Remove from active connections
        del self.active_connections[connection_id]
        
        # Remove from user connections
        if user_id in self.user_connections:
            self.user_connections[user_id].remove(connection_id)
            if not self.user_connections[user_id]:
                del self.user_connections[user_id]
                self.users[user_id].is_online = False
                self.users[user_id].last_seen = datetime.now()
        
        # Remove from room connections
        if room_id and room_id in self.room_connections:
            if connection_id in self.room_connections[room_id]:
                self.room_connections[room_id].remove(connection_id)
            
            if room_id in self.rooms:
                if user_id in self.rooms[room_id].users:
                    self.rooms[room_id].users.remove(user_id)
    
    async def join_room(self, connection_id: str, room_id: str, password: Optional[str] = None):
        """Join a room"""
        if connection_id not in self.active_connections:
            return False
        
        connection = self.active_connections[connection_id]
        user_id = connection.user_id
        
        # Check room exists
        if room_id not in self.rooms:
            return False
        
        room = self.rooms[room_id]
        
        # Check password for private rooms
        if room.is_private and room.password != password:
            return False
        
        # Check room capacity
        if len(room.users) >= room.max_users:
            return False
        
        # Leave current room if any
        if connection.room_id:
            await self.leave_room(connection_id)
        
        # Join new room
        connection.room_id = room_id
        connection.last_ping = datetime.now()
        
        if room_id not in self.room_connections:
            self.room_connections[room_id] = []
        self.room_connections[room_id].append(connection_id)
        
        if user_id not in room.users:
            room.users.append(user_id)
        
        if room_id not in self.users[user_id].rooms:
            self.users[user_id].rooms.append(room_id)
        
        # Initialize message history
        if room_id not in self.message_history:
            self.message_history[room_id] = []
        
        return True
    
    async def leave_room(self, connection_id: str):
        """Leave current room"""
        if connection_id not in self.active_connections:
            return
        
        connection = self.active_connections[connection_id]
        user_id = connection.user_id
        room_id = connection.room_id
        
        if room_id and room_id in self.room_connections:
            if connection_id in self.room_connections[room_id]:
                self.room_connections[room_id].remove(connection_id)
            
            if room_id in self.rooms and user_id in self.rooms[room_id].users:
                self.rooms[room_id].users.remove(user_id)
            
            if room_id in self.users[user_id].rooms:
                self.users[user_id].rooms.remove(room_id)
        
        connection.room_id = None
    
    async def send_personal_message(self, connection_id: str, message: WebSocketMessage):
        """Send message to specific connection"""
        if connection_id in self.active_connections:
            connection = self.active_connections[connection_id]
            try:
                await connection.websocket.send_text(message.json())
                return True
            except:
                return False
        return False
    
    async def broadcast_to_room(self, room_id: str, message: WebSocketMessage, exclude_connection: Optional[str] = None):
        """Broadcast message to all connections in room"""
        if room_id not in self.room_connections:
            return
        
        disconnected = []
        
        for connection_id in self.room_connections[room_id]:
            if exclude_connection and connection_id == exclude_connection:
                continue
            
            success = await self.send_personal_message(connection_id, message)
            if not success:
                disconnected.append(connection_id)
        
        # Clean up disconnected connections
        for conn_id in disconnected:
            self.disconnect(conn_id)
    
    async def broadcast_to_all(self, message: WebSocketMessage):
        """Broadcast message to all connected users"""
        disconnected = []
        
        for connection_id in self.active_connections:
            success = await self.send_personal_message(connection_id, message)
            if not success:
                disconnected.append(connection_id)
        
        # Clean up disconnected connections
        for conn_id in disconnected:
            self.disconnect(conn_id)
    
    def create_room(self, name: str, room_type: RoomType, description: str = None,
                    max_users: int = 100, is_private: bool = False, password: str = None) -> Room:
        """Create a new room"""
        room_id = str(uuid.uuid4())
        
        room = Room(
            id=room_id,
            name=name,
            type=room_type,
            description=description,
            max_users=max_users,
            is_private=is_private,
            password=password
        )
        
        self.rooms[room_id] = room
        return room
    
    def get_room(self, room_id: str) -> Optional[Room]:
        """Get room by ID"""
        return self.rooms.get(room_id)
    
    def get_user_rooms(self, user_id: str) -> List[Room]:
        """Get all rooms for a user"""
        user = self.users.get(user_id)
        if not user:
            return []
        
        return [self.rooms[room_id] for room_id in user.rooms if room_id in self.rooms]
    
    def get_online_users(self) -> List[User]:
        """Get all online users"""
        return [user for user in self.users.values() if user.is_online]
    
    def get_room_users(self, room_id: str) -> List[User]:
        """Get all users in a room"""
        if room_id not in self.rooms:
            return []
        
        room = self.rooms[room_id]
        return [self.users[user_id] for user_id in room.users if user_id in self.users]
    
    async def save_message(self, room_id: str, message: WebSocketMessage):
        """Save message to history"""
        if room_id not in self.message_history:
            self.message_history[room_id] = []
        
        self.message_history[room_id].append(message)
        
        # Keep only last 100 messages
        if len(self.message_history[room_id]) > 100:
            self.message_history[room_id] = self.message_history[room_id][-100:]
    
    def get_room_history(self, room_id: str, limit: int = 50) -> List[WebSocketMessage]:
        """Get message history for room"""
        if room_id not in self.message_history:
            return []
        
        return self.message_history[room_id][-limit:]
    
    async def heartbeat(self, connection_id: str):
        """Update connection heartbeat"""
        if connection_id in self.active_connections:
            self.active_connections[connection_id].last_ping = datetime.now()

# Initialize connection manager
manager = ConnectionManager()

# WebSocket endpoints
@app.websocket("/ws/{user_id}/{username}")
async def websocket_endpoint(websocket: WebSocket, user_id: str, username: str):
    """Main WebSocket endpoint"""
    connection_id = await manager.connect(websocket, user_id, username)
    
    try:
        while True:
            # Receive message
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            # Create message object
            message = WebSocketMessage(
                type=MessageType(message_data.get("type", "message")),
                data=message_data.get("data", {}),
                room_id=message_data.get("room_id"),
                user_id=user_id
            )
            
            # Handle different message types
            if message.type == MessageType.JOIN:
                room_id = message.data.get("room_id")
                password = message.data.get("password")
                
                success = await manager.join_room(connection_id, room_id, password)
                
                if success:
                    # Send join confirmation
                    join_message = WebSocketMessage(
                        type=MessageType.SYSTEM,
                        data={"message": f"Joined room {room_id}", "success": True},
                        room_id=room_id,
                        user_id="system"
                    )
                    await manager.send_personal_message(connection_id, join_message)
                    
                    # Notify room
                    notify_message = WebSocketMessage(
                        type=MessageType.SYSTEM,
                        data={"message": f"{username} joined the room"},
                        room_id=room_id,
                        user_id="system"
                    )
                    await manager.broadcast_to_room(room_id, notify_message)
                    
                    # Send room history
                    history = manager.get_room_history(room_id)
                    for hist_message in history:
                        await manager.send_personal_message(connection_id, hist_message)
                else:
                    # Send error
                    error_message = WebSocketMessage(
                        type=MessageType.SYSTEM,
                        data={"message": "Failed to join room", "success": False},
                        room_id=room_id,
                        user_id="system"
                    )
                    await manager.send_personal_message(connection_id, error_message)
            
            elif message.type == MessageType.LEAVE:
                await manager.leave_room(connection_id)
                
                leave_message = WebSocketMessage(
                    type=MessageType.SYSTEM,
                    data={"message": "Left room"},
                    user_id="system"
                )
                await manager.send_personal_message(connection_id, leave_message)
            
            elif message.type == MessageType.MESSAGE:
                room_id = message.room_id
                if room_id:
                    # Save message
                    await manager.save_message(room_id, message)
                    
                    # Broadcast to room
                    await manager.broadcast_to_room(room_id, message, connection_id)
                else:
                    # Send to all (global message)
                    await manager.broadcast_to_all(message)
            
            elif message.type == MessageType.TYPING:
                room_id = message.room_id
                if room_id:
                    # Broadcast typing indicator
                    await manager.broadcast_to_room(room_id, message, connection_id)
            
            elif message.type == MessageType.HEARTBEAT:
                await manager.heartbeat(connection_id)
                
                # Send heartbeat response
                heartbeat_response = WebSocketMessage(
                    type=MessageType.HEARTBEAT,
                    data={"timestamp": datetime.now().isoformat()},
                    user_id="system"
                )
                await manager.send_personal_message(connection_id, heartbeat_response)
    
    except WebSocketDisconnect:
        manager.disconnect(connection_id)
    except Exception as e:
        print(f"WebSocket error: {e}")
        manager.disconnect(connection_id)

# REST API for room management
@app.post("/rooms")
async def create_room(name: str, room_type: RoomType, description: str = None,
                    max_users: int = 100, is_private: bool = False, password: str = None):
    """Create a new room"""
    room = manager.create_room(
        name=name,
        room_type=room_type,
        description=description,
        max_users=max_users,
        is_private=is_private,
        password=password
    )
    return room.dict()

@app.get("/rooms")
async def list_rooms():
    """List all rooms"""
    rooms = []
    for room in manager.rooms.values():
        room_data = room.dict()
        room_data["current_users"] = len(room.users)
        rooms.append(room_data)
    
    return {"rooms": rooms}

@app.get("/rooms/{room_id}")
async def get_room_info(room_id: str):
    """Get room information"""
    room = manager.get_room(room_id)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    
    room_data = room.dict()
    room_data["users"] = [user.dict() for user in manager.get_room_users(room_id)]
    room_data["message_count"] = len(manager.get_room_history(room_id))
    
    return room_data

@app.get("/rooms/{room_id}/history")
async def get_room_history(room_id: str, limit: int = 50):
    """Get room message history"""
    if not manager.get_room(room_id):
        raise HTTPException(status_code=404, detail="Room not found")
    
    history = manager.get_room_history(room_id, limit)
    return {"messages": [msg.dict() for msg in history]}

@app.get("/users/online")
async def get_online_users():
    """Get all online users"""
    users = manager.get_online_users()
    return {"users": [user.dict() for user in users]}

@app.get("/users/{user_id}/rooms")
async def get_user_rooms(user_id: str):
    """Get rooms for a user"""
    rooms = manager.get_user_rooms(user_id)
    return {"rooms": [room.dict() for room in rooms]}

# Demo endpoints
@app.post("/demo/create-sample-rooms")
async def create_sample_rooms():
    """Create sample rooms for demonstration"""
    
    rooms = []
    
    # Public chat room
    public_room = manager.create_room(
        name="General Chat",
        room_type=RoomType.PUBLIC,
        description="General discussion room",
        max_users=50
    )
    rooms.append(public_room)
    
    # Private room
    private_room = manager.create_room(
        name="VIP Lounge",
        room_type=RoomType.PRIVATE,
        description="Exclusive VIP room",
        max_users=20,
        is_private=True,
        password="vip123"
    )
    rooms.append(private_room)
    
    # Tech discussion
    tech_room = manager.create_room(
        name="Tech Talk",
        room_type=RoomType.PUBLIC,
        description="Technology discussions",
        max_users=30
    )
    rooms.append(tech_room)
    
    return {
        "message": f"Created {len(rooms)} sample rooms",
        "rooms": [room.dict() for room in rooms],
        "passwords": {
            "VIP Lounge": "vip123"
        }
    }

@app.post("/demo/simulate-users")
async def simulate_users():
    """Simulate multiple users joining rooms"""
    
    # Create sample users
    users = [
        {"id": "user1", "username": "Alice"},
        {"id": "user2", "username": "Bob"},
        {"id": "user3", "username": "Charlie"}
    ]
    
    # Create rooms if not exists
    if not manager.rooms:
        await create_sample_rooms()
    
    room_ids = list(manager.rooms.keys())
    
    simulation_results = []
    
    for user in users:
        # Mark user as online
        if user["id"] not in manager.users:
            manager.users[user["id"]] = User(id=user["id"], username=user["username"])
        
        manager.users[user["id"]].is_online = True
        
        # Join random room
        if room_ids:
            room_id = room_ids[len(user["id"]) % len(room_ids)]
            user_rooms = manager.users[user["id"]].rooms
            if room_id not in user_rooms:
                user_rooms.append(room_id)
                manager.rooms[room_id].users.append(user["id"])
        
        simulation_results.append({
            "user": user,
            "joined_room": room_id if room_ids else None,
            "status": "online"
        })
    
    return {
        "message": "User simulation completed",
        "simulated_users": len(users),
        "results": simulation_results,
        "online_count": len(manager.get_online_users())
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced WebSocket Patterns",
        "message_types": [t.value for t in MessageType],
        "room_types": [t.value for t in RoomType],
        "endpoints": {
            "websocket": "WS /ws/{user_id}/{username}",
            "rooms": {
                "create": "POST /rooms",
                "list": "GET /rooms",
                "get": "GET /rooms/{room_id}",
                "history": "GET /rooms/{room_id}/history"
            },
            "users": {
                "online": "GET /users/online",
                "user_rooms": "GET /users/{user_id}/rooms"
            }
        },
        "demo": {
            "create_rooms": "/demo/create-sample-rooms",
            "simulate_users": "/demo/simulate-users"
        },
        "features": [
            "Real-time messaging",
            "Room management",
            "User presence",
            "Message history",
            "Private rooms",
            "Typing indicators",
            "Heartbeat mechanism",
            "Connection management"
        ],
        "websocket_patterns": {
            "broadcast": "Send message to all users",
            "room_based": "Send message to specific room",
            "direct_message": "Send message to specific user",
            "presence": "Track user online status",
            "heartbeat": "Keep connection alive"
        },
        "usage": {
            "connect": "Connect to WS /ws/{user_id}/{username}",
            "join_room": "Send {type: 'join', data: {room_id: 'room_id'}}",
            "send_message": "Send {type: 'message', data: {text: 'Hello'}, room_id: 'room_id'}",
            "typing": "Send {type: 'typing', data: {is_typing: true}, room_id: 'room_id'}"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
