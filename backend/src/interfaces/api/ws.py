from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from application.realtime.connection_manager import ws_manager

router = APIRouter(prefix="/api", tags=["realtime"])


@router.websocket("/ws")
async def dashboard_websocket(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)