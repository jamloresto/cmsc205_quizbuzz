from fastapi import APIRouter, HTTPException, Body, Path
from .state import ROOMS, Room, Client
from .schemas import CreateRoomIn, JoinRoomIn, StartRoundIn
from .utils import now_ms
from .ws_routes import broadcast_room  # reuse broadcast helper

router = APIRouter()

@router.post("/rooms")
async def create_room(payload: CreateRoomIn):
    code = payload.room_code.upper()
    if code in ROOMS:
        raise HTTPException(409, "Room already exists")
    room = Room(code=code, teacher_id=payload.teacher_id)
    room.clients[payload.teacher_id] = Client(payload.teacher_id, "teacher")
    ROOMS[code] = room
    return {"ok": True, "room": room.snapshot()}

@router.post("/rooms/{code}/join")
async def join_room(code: str = Path(...), payload: JoinRoomIn = Body(...)):
    code = code.upper()
    room = ROOMS.get(code)
    if not room:
        raise HTTPException(404, "Room not found")
    async with room.lock:
        room.clients[payload.client_id] = Client(payload.client_id, payload.role)
    return {"ok": True, "room": room.snapshot()}

@router.post("/rooms/{code}/start")
async def start_round(code: str, payload: StartRoundIn = Body(default=StartRoundIn())):
    code = code.upper()
    room = ROOMS.get(code)
    if not room:
        raise HTTPException(404, "Room not found")
    async with room.lock:
        room.status = "open"
        room.question = payload.question if payload.question is not None else (room.question + 1)
        room.winner_client_id = None
    await broadcast_room(room, {"type": "round_open", "question": room.question, "serverTs": now_ms()})
    return {"ok": True, "room": room.snapshot()}

@router.post("/rooms/{code}/lock")
async def lock_round(code: str):
    code = code.upper()
    room = ROOMS.get(code)
    if not room:
        raise HTTPException(404, "Room not found")
    async with room.lock:
        room.status = "locked"
    await broadcast_room(room, {"type": "round_locked", "question": room.question})
    return {"ok": True, "room": room.snapshot()}

@router.get("/rooms/{code}/state")
async def room_state(code: str):
    code = code.upper()
    room = ROOMS.get(code)
    if not room:
        raise HTTPException(404, "Room not found")
    return {"ok": True, "room": room.snapshot()}
