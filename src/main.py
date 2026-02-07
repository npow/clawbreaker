"""FastAPI application entry point"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

from .config import settings
from .api import scan_router, report_router

app = FastAPI(
    title="CLAW-BREAKER API",
    description="Pre-Installation Security Scanner for OpenClaw Skills",
    version=settings.app_version
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers first
app.include_router(scan_router)
app.include_router(report_router)

# API endpoints
@app.get("/api")
async def api_info():
    """API info endpoint"""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "status": "running",
        "docs": "/docs",
        "ui": "/"
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}

# Serve static files and UI (register last to avoid conflicts)
static_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")
static_dir = os.path.abspath(static_dir)  # Ensure absolute path
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")
    
    @app.get("/", include_in_schema=False)
    async def serve_ui():
        """Serve the web UI"""
        index_path = os.path.join(static_dir, "index.html")
        if os.path.exists(index_path):
            return FileResponse(index_path)
        return {"message": "UI not found. API is running. Use /docs for API documentation."}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_reload
    )
