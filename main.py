"""SwarmAgent — FastAPI 入口"""
import os
import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse

from app.core.logging_config import setup_logging, get_logger
from app.core.security import APIKeyMiddleware
from app.api.chat import router as chat_router
from app.api.sessions import router as sessions_router
from app.api.session_control import router as session_control_router
from app.api.health import router as health_router

# Setup logging
setup_logging(log_level="INFO", log_format="console")
logger = get_logger("main")

app = FastAPI(title="SwarmAgent", version="2.3.0")
app.add_middleware(APIKeyMiddleware)

# API routers
app.include_router(health_router)
app.include_router(chat_router, prefix="/v1")
app.include_router(sessions_router, prefix="/v1")
app.include_router(session_control_router, prefix="/v1")

# Static files (frontend)
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
async def root():
    return RedirectResponse(url="/static/index.html")


if __name__ == "__main__":
    logger.info("swarmagent_starting", host="0.0.0.0", port=8000)
    reload_enabled = os.environ.get("SWARM_RELOAD", "").lower() in {"1", "true", "yes"}
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=reload_enabled)
