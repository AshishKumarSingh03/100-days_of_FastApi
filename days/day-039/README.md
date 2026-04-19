# Day 039 - Real-Time Chat Application with WebSockets

🎯 **Objective**
Build a production-ready real-time chat application using WebSockets with rooms, authentication, and message persistence.

📚 **Project Features**
- WebSocket connection management
- Chat rooms/channels
- User authentication
- Message history
- Typing indicators
- Online/offline status

## Architecture

```
Chat Application
├── WebSocket Manager (connections, rooms)
├── Message Service (persist, broadcast)
├── Auth Guard (validate tokens)
└── Frontend (HTML/JS or React/Vue)
```

## Key Components

**Room-Based Broadcasting:**
```python
class ChatManager:
    def __init__(self):
        self.rooms: Dict[str, List[WebSocket]] = {}
    
    async def join_room(self, room: str, websocket: WebSocket):
        if room not in self.rooms:
            self.rooms[room] = []
        self.rooms[room].append(websocket)
    
    async def broadcast_to_room(self, room: str, message: str):
        if room in self.rooms:
            for conn in self.rooms[room]:
                await conn.send_json(message)
```

🔍 **Real-World Context**
Slack clones, customer support chat, team collaboration, live events
