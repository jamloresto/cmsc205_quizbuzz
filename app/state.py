import asyncio
from typing import Dict, Optional, Set
from fastapi import WebSocket
from .utils import now_ms

class Client:
    def __init__(self, client_id: str, role: str):
        self.client_id = client_id
        self.role = role  # "teacher" | "student"
        self.last_seen_ms = now_ms()

class Room:
    def __init__(self, code: str, teacher_id: str):
        self.code = code
        self.teacher_id = teacher_id
        self.status = "idle"  # idle | open | locked
        self.question = 0
        self.winner_client_id: Optional[str] = None

        self.clients: Dict[str, Client] = {}  # client_id -> Client
        self.sockets: Dict[str, Set[WebSocket]] = {
            "teacher": set(),
            "student": set(),
        }
        self.lock = asyncio.Lock()

    def snapshot(self) -> dict:
        return {
            "code": self.code,
            "status": self.status,
            "question": self.question,
            "winner": self.winner_client_id,
            "teacherPresent": len(self.sockets["teacher"]) > 0,
            "students": [cid for cid, c in self.clients.items() if c.role == "student"],
        }

ROOMS: Dict[str, Room] = {}
