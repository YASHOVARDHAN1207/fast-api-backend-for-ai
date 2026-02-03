"""WebSocket support for real-time call updates"""

import json
import logging
import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db, async_session
from models import Call

logger = logging.getLogger(__name__)
router = APIRouter(tags=["websocket"])

# Active connections
class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[str, list[WebSocket]] = {}
    
    async def connect(self, call_id: str, websocket: WebSocket):
        await websocket.accept()
        if call_id not in self.active_connections:
            self.active_connections[call_id] = []
        self.active_connections[call_id].append(websocket)
        logger.info(f"WebSocket connected for call {call_id}")
    
    def disconnect(self, call_id: str, websocket: WebSocket):
        self.active_connections[call_id].remove(websocket)
        if not self.active_connections[call_id]:
            del self.active_connections[call_id]
        logger.info(f"WebSocket disconnected for call {call_id}")
    
    async def broadcast(self, call_id: str, message: dict):
        if call_id not in self.active_connections:
            return
        
        for websocket in self.active_connections[call_id]:
            try:
                await websocket.send_json(message)
            except Exception as e:
                logger.error(f"Error sending WebSocket message: {e}")


manager = ConnectionManager()


@router.websocket("/ws/call/{call_id}")
async def websocket_call_stream(websocket: WebSocket, call_id: str):
    """
    WebSocket endpoint for real-time call status updates
    
    Sends periodic updates about call status, transcription progress, etc.
    """
    await manager.connect(call_id, websocket)
    
    try:
        while True:
            # Get current call status
            async with async_session() as db:
                from sqlalchemy import select
                stmt = select(Call).where(Call.id == call_id)
                result = await db.execute(stmt)
                call = result.scalars().first()
                
                if call:
                    message = {
                        "type": "call_update",
                        "call_id": call.id,
                        "status": call.status.value,
                        "received_packets": call.received_packets,
                        "transcription": call.transcription,
                        "sentiment": call.sentiment.value if call.sentiment else None,
                        "confidence": call.confidence_score,
                        "retry_count": call.retry_count,
                    }
                    await websocket.send_json(message)
            
            # Send updates every 2 seconds
            await asyncio.sleep(2)
    
    except WebSocketDisconnect:
        manager.disconnect(call_id, websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(call_id, websocket)


@router.websocket("/ws/dashboard")
async def websocket_dashboard_stream(websocket: WebSocket):
    """
    WebSocket endpoint for dashboard real-time updates
    
    Broadcasts aggregated statistics about all calls
    """
    await websocket.accept()
    
    try:
        while True:
            # Get aggregated stats
            async with async_session() as db:
                from sqlalchemy import select, func
                from models import CallStatus
                
                # Count by status
                stats = {}
                for status in CallStatus:
                    stmt = select(func.count(Call.id)).where(Call.status == status)
                    result = await db.execute(stmt)
                    stats[status.value] = result.scalar() or 0
                
                # Get recent completed calls count
                stmt = select(func.count(Call.id)).where(
                    Call.status == CallStatus.COMPLETED
                )
                result = await db.execute(stmt)
                completed = result.scalar() or 0
                
                message = {
                    "type": "dashboard_update",
                    "timestamp": asyncio.get_event_loop().time(),
                    "stats": stats,
                    "total_completed": completed,
                }
                await websocket.send_json(message)
            
            # Send updates every 5 seconds
            await asyncio.sleep(5)
    
    except WebSocketDisconnect:
        logger.info("Dashboard WebSocket disconnected")
    except Exception as e:
        logger.error(f"Dashboard WebSocket error: {e}")
