import json, asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from .state import ROOMS, Client, Room
from .utils import now_ms, broadcast_to_sockets
from .db import persist_event
from .config import PING_INTERVAL

router_ws = APIRouter()

async def broadcast_room(room: Room, payload: dict):
    dead = []
    for role in ("teacher", "student"):
        await broadcast_to_sockets(list(room.sockets[role]), payload)
        # cleanup of dead sockets handled on send failure in utils; we just prune sets:
        for ws in list(room.sockets[role]):
            if ws.client_state.name != "CONNECTED":
                dead.append((role, ws))
    for role, ws in dead:
        room.sockets[role].discard(ws)

@router_ws.websocket("/ws/{code}")
async def ws_room(
    websocket: WebSocket,
    code: str,
    role: str = Query(..., pattern="^(teacher|student)$"),
    clientId: str = Query(..., alias="clientId")
):
    await websocket.accept()
    code = code.upper()
    room = ROOMS.get(code)
    if not room:
        await websocket.send_text(json.dumps({"type": "error", "message": "room_not_found"}))
        await websocket.close(code=1001)
        return

    # Autoregister if not joined via HTTP
    async with room.lock:
        if clientId not in room.clients:
            room.clients[clientId] = Client(clientId, role)
        room.sockets[role].add(websocket)

    # Initial snapshot
    await websocket.send_text(json.dumps({"type": "room_state", "room": room.snapshot()}))

    # Background pinger
    async def pinger():
        try:
            while True:
                await asyncio.sleep(PING_INTERVAL)
                await websocket.send_text(json.dumps({"type": "ping", "serverTs": now_ms()}))
        except Exception:
            pass

    ping_task = asyncio.create_task(pinger())

    try:
        while True:
            raw = await websocket.receive_text()
            msg = json.loads(raw)
            mtype = msg.get("type")

            # Ack every message that has msgId
            if "msgId" in msg:
                await websocket.send_text(json.dumps({"type": "ack", "msgId": msg["msgId"]}))

            if mtype == "ping":
                room.clients[clientId].last_seen_ms = now_ms()
                await websocket.send_text(json.dumps({"type": "pong", "serverTs": now_ms()}))

            elif mtype == "buzz":
                msg_id = msg.get("msgId", f"m-{now_ms()}")
                async with room.lock:
                    if room.status != "open" or room.winner_client_id is not None:
                        await websocket.send_text(json.dumps({"type": "late", "question": room.question}))
                        await persist_event(code, room.question, clientId, accepted=False, msg_id=msg_id)
                        continue

                    # Accept first valid press
                    room.winner_client_id = clientId
                    room.status = "locked"

                await broadcast_room(room, {
                    "type": "winner",
                    "question": room.question,
                    "clientId": clientId,
                    "serverTs": now_ms()
                })
                await persist_event(code, room.question, clientId, accepted=True, msg_id=msg_id)

            elif mtype == "request_state":
                await websocket.send_text(json.dumps({"type": "room_state", "room": room.snapshot()}))

            else:
                await websocket.send_text(json.dumps({"type": "error", "message": "unknown_type"}))

    except WebSocketDisconnect:
        pass
    finally:
        ping_task.cancel()
        async with room.lock:
            for role_key in ("teacher", "student"):
                room.sockets[role_key].discard(websocket)
