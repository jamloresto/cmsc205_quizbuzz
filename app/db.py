import aiosqlite
from .config import DB_PATH
from .utils import now_ms, checksum_str

CREATE_SQL = """
CREATE TABLE IF NOT EXISTS events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  room TEXT NOT NULL,
  question INTEGER NOT NULL,
  client_id TEXT NOT NULL,
  ts_ms INTEGER NOT NULL,
  accepted INTEGER NOT NULL, -- 1 accepted, 0 late
  msg_id TEXT NOT NULL,
  checksum TEXT NOT NULL
);
"""

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(CREATE_SQL)
        await db.commit()

async def persist_event(room: str, question: int, client_id: str, accepted: bool, msg_id: str):
    ts = now_ms()
    csum = checksum_str(room, question, client_id, ts, int(accepted), msg_id)
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO events(room, question, client_id, ts_ms, accepted, msg_id, checksum)"
            " VALUES (?,?,?,?,?,?,?)",
            (room, question, client_id, ts, 1 if accepted else 0, msg_id, csum)
        )
        await db.commit()
