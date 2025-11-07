"""FastAPI application entry point."""

import os
import time
import json
from contextlib import asynccontextmanager
from typing import AsyncGenerator

import structlog
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv

from posture_monitor.api.routes import api_router
from posture_monitor.core.config import get_settings
from posture_monitor.core.logging import setup_logging
from posture_monitor.agents.agent_service import register_posture_agent

# Load environment variables from .env.local
load_dotenv('.env.local')

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan manager."""
    # Startup
    setup_logging()
    logger.info("=" * 80)
    logger.info("🚀 Posture Monitor Backend Starting Up")
    logger.info("=" * 80)
    logger.info("Environment", environment=os.getenv('ENVIRONMENT', 'development'))
    logger.info("AWS Region", region=os.getenv('AWS_REGION', 'us-west-2'))
    logger.info("Debug Mode", debug=os.getenv('DEBUG', 'true'))
    
    # Register posture agent
    logger.info("📋 Registering posture agent...")
    register_posture_agent()
    logger.info("✅ Posture agent registered successfully")
    
    # Log available routes
    logger.info("📍 API Routes available at /api/v1")
    logger.info("📖 API Documentation available at /docs")
    logger.info("🎯 Health check available at /health")
    logger.info("=" * 80)
    logger.info("✅ Backend Ready - Listening on http://0.0.0.0:8000")
    logger.info("=" * 80)
    
    yield
    
    # Shutdown
    logger.info("=" * 80)
    logger.info("🛑 Posture Monitor Backend Shutting Down")
    logger.info("=" * 80)


def create_app() -> FastAPI:
    """Create and configure FastAPI application."""
    settings = get_settings()
    
    app = FastAPI(
        title="Posture Monitor Backend",
        description="AI-powered posture monitoring with conversational agent",
        version="0.1.0",
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
    )
    
    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Request/Response logging middleware
    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        """Log all incoming requests and outgoing responses."""
        request_id = str(time.time())
        start_time = time.time()
        
        # Log incoming request
        logger.info(
            "📨 INCOMING REQUEST",
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            query_params=dict(request.query_params),
            client=request.client.host if request.client else "unknown",
        )
        
        # Process request
        try:
            response = await call_next(request)
            duration_ms = (time.time() - start_time) * 1000
            
            # Log successful response
            logger.info(
                "✅ REQUEST COMPLETE",
                request_id=request_id,
                method=request.method,
                path=request.url.path,
                status_code=response.status_code,
                duration_ms=f"{duration_ms:.2f}ms"
            )
            
            return response
            
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            
            # Log error
            logger.error(
                "❌ REQUEST FAILED",
                request_id=request_id,
                method=request.method,
                path=request.url.path,
                error=str(e),
                error_type=type(e).__name__,
                duration_ms=f"{duration_ms:.2f}ms"
            )
            
            # Return error response
            return JSONResponse(
                status_code=500,
                content={
                    "error": str(e),
                    "error_type": type(e).__name__,
                    "request_id": request_id
                }
            )
    
    # Include API routes
    app.include_router(api_router, prefix="/api/v1")
    
    # Root endpoint
    @app.get("/")
    async def root():
        """Root endpoint with service information."""
        return {
            "service": "Posture Monitor Backend",
            "version": "0.1.0",
            "status": "running",
            "docs": "/docs",
            "api": "/api/v1"
        }
    
    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn
    
    settings = get_settings()
    uvicorn.run(
        "posture_monitor.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.environment == "development",
        log_config=None,
    )

