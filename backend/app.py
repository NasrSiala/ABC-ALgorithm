"""
FastAPI Application - ABC Algorithm Experiment Platform
"""

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from sqlalchemy import text
import logging
import os
from pathlib import Path

from .config import settings
from .database import init_db, get_db
from .routes import experiments, results, jobs, auth
from .middleware.rate_limit import RateLimitMiddleware

logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting ABC Experiment Platform")
    await init_db()
    results_dir = Path(settings.RESULTS_DIR)
    results_dir.mkdir(parents=True, exist_ok=True)
    yield
    logger.info("Shutting down ABC Experiment Platform")

app = FastAPI(
    title="ABC Algorithm Experiment Platform",
    description="API for running and analyzing Artificial Bee Colony algorithm experiments",
    version="1.0.0",
    lifespan=lifespan
)

# Add rate limiting middleware (before CORS)
app.add_middleware(
    RateLimitMiddleware,
    rate=settings.RATE_LIMIT_REQUESTS,
    per=settings.RATE_LIMIT_WINDOW,
    exclude_paths=["/health", "/docs", "/openapi.json", "/redoc"]
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["authentication"])
app.include_router(experiments.router, prefix="/api/experiments", tags=["experiments"])
app.include_router(results.router, prefix="/api/results", tags=["results"])
app.include_router(jobs.router, prefix="/api/jobs", tags=["jobs"])

if os.path.exists(settings.RESULTS_DIR):
    app.mount("/static/results", StaticFiles(directory=settings.RESULTS_DIR), name="results")

@app.get("/")
async def root():
    return {"message": "ABC Algorithm Experiment Platform API", "version": "1.0.0"}

@app.get("/health")
async def health_check(db=Depends(get_db)):
    """Health check with database connectivity verification"""
    db_status = "connected"
    try:
        await db.execute(text("SELECT 1"))
    except Exception:
        logger.exception("Database health check failed")
        db_status = "error"
    return {"status": "healthy", "database": db_status}

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})

class ConnectionManager:
    def __init__(self):
        self.active_connections: dict = {}

    async def connect(self, websocket: WebSocket, job_id: str):
        await websocket.accept()
        if job_id not in self.active_connections:
            self.active_connections[job_id] = []
        self.active_connections[job_id].append(websocket)

    def disconnect(self, websocket: WebSocket, job_id: str):
        if job_id in self.active_connections:
            self.active_connections[job_id].remove(websocket)

    async def broadcast(self, job_id: str, message: dict):
        if job_id in self.active_connections:
            for connection in self.active_connections[job_id]:
                try:
                    await connection.send_json(message)
                except:
                    pass

manager = ConnectionManager()

@app.websocket("/ws/jobs/{job_id}")
async def websocket_endpoint(websocket: WebSocket, job_id: str):
    await manager.connect(websocket, job_id)
    try:
        while True:
            data = await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket, job_id)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=settings.PORT, reload=settings.DEBUG)
