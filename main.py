from fastapi import FastAPI, WebSocket, WebSocketDisconnect

from database import engine, Base
from routers import chargers
from routers import transactions
from websocket_handler import manager, handle_ocpp_message

import json


app = FastAPI()

Base.metadata.create_all(bind=engine)  #automatically create database tables, current models structure.

app.include_router(chargers.router)
app.include_router(transactions.router)


@app.get("/")
def home():
    return {"message": "Mini CSMS is running!"}


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):

    await manager.connect(websocket)

    try:

        while True:

            data = await websocket.receive_text()

            message = json.loads(data)

            await handle_ocpp_message(
                websocket,
                message
            )

    except WebSocketDisconnect:

        manager.disconnect(websocket)

    except Exception as e:

        print("WebSocket Error:", e)
        manager.disconnect(websocket)