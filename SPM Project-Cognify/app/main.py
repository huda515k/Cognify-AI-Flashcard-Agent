"""Main FastAPI application."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import create_tables
from app.routers import auth, flashcards, preferences, curriculum

# Create FastAPI app
app = FastAPI(
    title="Cognify - Adaptive Learning Assistant",
    description="An AI-powered flashcard system with adaptive learning capabilities",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers with /api prefix
app.include_router(auth.router, prefix="/api")
app.include_router(flashcards.router, prefix="/api")
app.include_router(preferences.router, prefix="/api")
app.include_router(curriculum.router, prefix="/api")

# Analytics endpoint is already available via flashcards router at /api/flashcards/analytics/learning
# But frontend expects /api/analytics/learning, so we add an alias
# Analytics works without authentication
from app.routers.flashcards import get_learning_analytics
app.add_api_route(
    "/api/analytics/learning", 
    get_learning_analytics, 
    methods=["GET"], 
    tags=["analytics"]
)


@app.on_event("startup")
async def startup_event():
    """Initialize database tables on startup."""
    create_tables()


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Welcome to Cognify - Adaptive Learning Assistant",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
