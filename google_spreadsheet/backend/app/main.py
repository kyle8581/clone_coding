from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from app.config import settings
from app.database import Base, engine, get_db
from app.routers import auth, spreadsheets, sheets, cells, operations
from app.websocket import manager
from app.models import User
import json

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Google Sheets Clone API",
    description="A comprehensive spreadsheet application API",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(spreadsheets.router)
app.include_router(sheets.router)
app.include_router(cells.router)
app.include_router(operations.router)


@app.get("/")
def root():
    """Root endpoint"""
    return {
        "message": "Google Sheets Clone API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


@app.websocket("/ws/{spreadsheet_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    spreadsheet_id: int,
    token: str = Query(...),
    db: Session = Depends(get_db)
):
    """WebSocket endpoint for real-time collaboration"""
    # Verify token and get user
    try:
        from jose import jwt
        from app.config import settings
        
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: int = payload.get("sub")
        
        if user_id is None:
            await websocket.close(code=1008)
            return
        
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            await websocket.close(code=1008)
            return
        
    except Exception as e:
        await websocket.close(code=1008)
        return
    
    # Connect user
    await manager.connect(websocket, spreadsheet_id, user.id, user.username)
    
    try:
        # Send current active users
        active_users = manager.get_active_users(spreadsheet_id)
        await manager.send_personal_message(
            {"type": "active_users", "users": active_users},
            websocket
        )
        
        # Listen for messages
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # Broadcast cell updates to other users
            if message.get("type") == "cell_update":
                await manager.broadcast_to_spreadsheet(
                    spreadsheet_id,
                    {
                        "type": "cell_update",
                        "user_id": user.id,
                        "username": user.username,
                        "data": message.get("data")
                    },
                    exclude=websocket
                )
            
            # Broadcast cursor position
            elif message.get("type") == "cursor_position":
                await manager.broadcast_to_spreadsheet(
                    spreadsheet_id,
                    {
                        "type": "cursor_position",
                        "user_id": user.id,
                        "username": user.username,
                        "position": message.get("position")
                    },
                    exclude=websocket
                )
            
            # Broadcast selection
            elif message.get("type") == "selection":
                await manager.broadcast_to_spreadsheet(
                    spreadsheet_id,
                    {
                        "type": "selection",
                        "user_id": user.id,
                        "username": user.username,
                        "selection": message.get("selection")
                    },
                    exclude=websocket
                )
            
            # Handle other message types
            else:
                await manager.broadcast_to_spreadsheet(
                    spreadsheet_id,
                    message,
                    exclude=websocket
                )
    
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        # Notify others that user left
        await manager.broadcast_to_spreadsheet(
            spreadsheet_id,
            {
                "type": "user_left",
                "user_id": user.id,
                "username": user.username
            }
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

