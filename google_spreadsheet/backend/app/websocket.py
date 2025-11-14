from fastapi import WebSocket, WebSocketDisconnect
from typing import Dict, List, Set
import json


class ConnectionManager:
    """Manage WebSocket connections for real-time collaboration"""
    
    def __init__(self):
        # Map of spreadsheet_id -> set of WebSocket connections
        self.active_connections: Dict[int, Set[WebSocket]] = {}
        # Map of WebSocket -> user info
        self.connection_info: Dict[WebSocket, Dict] = {}
    
    async def connect(self, websocket: WebSocket, spreadsheet_id: int, user_id: int, username: str):
        """Accept a new WebSocket connection"""
        await websocket.accept()
        
        if spreadsheet_id not in self.active_connections:
            self.active_connections[spreadsheet_id] = set()
        
        self.active_connections[spreadsheet_id].add(websocket)
        self.connection_info[websocket] = {
            "spreadsheet_id": spreadsheet_id,
            "user_id": user_id,
            "username": username
        }
        
        # Notify others that a new user joined
        await self.broadcast_to_spreadsheet(
            spreadsheet_id,
            {
                "type": "user_joined",
                "user_id": user_id,
                "username": username
            },
            exclude=websocket
        )
    
    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection"""
        if websocket in self.connection_info:
            info = self.connection_info[websocket]
            spreadsheet_id = info["spreadsheet_id"]
            
            if spreadsheet_id in self.active_connections:
                self.active_connections[spreadsheet_id].discard(websocket)
                
                # Remove empty sets
                if not self.active_connections[spreadsheet_id]:
                    del self.active_connections[spreadsheet_id]
            
            del self.connection_info[websocket]
    
    async def broadcast_to_spreadsheet(self, spreadsheet_id: int, message: dict, exclude: WebSocket = None):
        """Broadcast a message to all connections for a spreadsheet"""
        if spreadsheet_id not in self.active_connections:
            return
        
        message_json = json.dumps(message)
        disconnected = []
        
        for connection in self.active_connections[spreadsheet_id]:
            if connection != exclude:
                try:
                    await connection.send_text(message_json)
                except:
                    disconnected.append(connection)
        
        # Clean up disconnected connections
        for connection in disconnected:
            self.disconnect(connection)
    
    async def send_personal_message(self, message: dict, websocket: WebSocket):
        """Send a message to a specific connection"""
        try:
            await websocket.send_text(json.dumps(message))
        except:
            self.disconnect(websocket)
    
    def get_active_users(self, spreadsheet_id: int) -> List[Dict]:
        """Get list of active users for a spreadsheet"""
        if spreadsheet_id not in self.active_connections:
            return []
        
        users = []
        seen_users = set()
        
        for connection in self.active_connections[spreadsheet_id]:
            if connection in self.connection_info:
                info = self.connection_info[connection]
                user_id = info["user_id"]
                
                if user_id not in seen_users:
                    users.append({
                        "user_id": user_id,
                        "username": info["username"]
                    })
                    seen_users.add(user_id)
        
        return users


manager = ConnectionManager()

