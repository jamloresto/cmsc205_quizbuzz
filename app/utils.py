import time, hashlib, json
from typing import Any, Dict, List
from fastapi import WebSocket

def now_ms() -> int:
    return int(time.time() * 1000)

def checksum_str(*parts: Any) -> str:
    h = hashlib.sha256()
    for p in parts:
        h.update(str(p).encode("utf-8"))
    return h.hexdigest()

async def broadcast_to_sockets(sockets: List[WebSocket], payload: Dict):
    """Send JSON to a list of sockets; drop dead ones."""
    data = json.dumps(payload)
    dead = []
    for ws in list(sockets):
        try:
            await ws.send_text(data)
        except Exception:
            dead.append(ws)
    for ws in dead:
        # caller is responsible for removing from any room sets
        try:
            await ws.close()
        except Exception:
            pass
