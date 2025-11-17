"""
LifeOS - Main FastAPI Application
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api import timeline, planner, knowledge, financial, health, goals


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="The Operating System for Your Real Life",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check
@app.get("/")
async def root():
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "message": "Welcome to LifeOS - The Operating System for Your Real Life",
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


# Include routers
app.include_router(timeline.router, prefix="/api/timeline", tags=["Timeline"])
app.include_router(planner.router, prefix="/api/planner", tags=["AI Planner"])
app.include_router(knowledge.router, prefix="/api/knowledge", tags=["Knowledge Graph"])
app.include_router(financial.router, prefix="/api/financial", tags=["Financial"])
app.include_router(health.router, prefix="/api/health", tags=["Health"])
app.include_router(goals.router, prefix="/api/goals", tags=["Goals"])


# Startup event
@app.on_event("startup")
async def startup_event():
    """
    Initialize on startup
    """
    print(f"🚀 {settings.APP_NAME} v{settings.APP_VERSION} starting...")
    print(f"📊 Debug mode: {settings.DEBUG}")
    print(f"🤖 AI Planning: {settings.ENABLE_AI_PLANNING}")
    print(f"🧠 Knowledge Graph: {settings.ENABLE_KNOWLEDGE_GRAPH}")
    print(f"💰 Financial Tracking: {settings.ENABLE_FINANCIAL_TRACKING}")


# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """
    Cleanup on shutdown
    """
    print(f"👋 {settings.APP_NAME} shutting down...")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
    )
