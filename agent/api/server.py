from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from typing import List
import json
from core.planner import Or1yPlanner
import asyncio

app = FastAPI()
planner = Or1yPlanner()

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            await connection.send_json(message)

manager = ConnectionManager()

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            try:
                command_data = json.loads(data)
                if command_data.get("type") == "command":
                    # Pass to planner
                    asyncio.create_task(
                        planner.execute_task(command_data.get("text"), manager.broadcast)
                    )
            except json.JSONDecodeError:
                pass
    except WebSocketDisconnect:
        manager.disconnect(websocket)
