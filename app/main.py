from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import ALLOW_ORIGINS
from .db import init_db
from .http_routes import router as http_router
from .ws_routes import router_ws

app = FastAPI(title="QuizBuzz Server", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOW_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup():
    await init_db()

# Mount routers
app.include_router(http_router)
app.include_router(router_ws)
