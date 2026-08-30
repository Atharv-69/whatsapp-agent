from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
import time

from app.core.config import settings
from app.core.database import engine, Base, SessionLocal
from app.core.logging import setup_logging, logger
from app.services.templates.seed_templates import seed_business_types

# API Routers
from app.api.v1.auth import router as auth_router
from app.api.v1.businesses import router as businesses_router
from app.api.v1.webhooks_whatsapp import router as webhooks_router
from app.api.v1.conversations import router as conversations_router
from app.api.v1.customers import router as customers_router
from app.api.v1.leads import router as leads_router
from app.api.v1.enquiries import router as enquiries_router
from app.api.v1.knowledge import router as knowledge_router
from app.api.v1.rules import router as rules_router
from app.api.v1.knowledge_gaps import router as knowledge_gaps_router
from app.api.v1.analytics import router as analytics_router
from app.api.v1.testing_sandbox import router as testing_sandbox_router
from app.api.v1.team import router as team_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize logging
    setup_logging()
    logger.info("Initializing WhatsApp Business Assistant Application...")
    
    # Create DB tables if not exist
    Base.metadata.create_all(bind=engine)
    
    # Seed initial business type templates
    db = SessionLocal()
    try:
        seed_business_types(db)
        logger.info("Business templates successfully seeded.")
    finally:
        db.close()
        
    yield
    logger.info("Shutting down WhatsApp Business Assistant Application...")

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url=f"{settings.API_V1_STR}/docs",
    redoc_url=f"{settings.API_V1_STR}/redoc",
    lifespan=lifespan
)

# CORS Configuration
cors_origins = settings.CORS_ORIGINS if settings.CORS_ORIGINS else ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request Timing & Logging Middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = (time.time() - start_time) * 1000
    response.headers["X-Process-Time-Ms"] = f"{process_time:.2f}"
    return response

# Liveness Health Check
@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "environment": settings.ENVIRONMENT,
        "ai_provider": settings.AI_PROVIDER,
        "whatsapp_provider": settings.WHATSAPP_PROVIDER,
        "version": "1.0.0"
    }

# Readiness Health Check (Verifies database connectivity)
@app.get("/health/ready", tags=["Health"])
def readiness_check():
    try:
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
        return {
            "status": "ready",
            "database": "connected",
            "environment": settings.ENVIRONMENT
        }
    except Exception as e:
        logger.error(f"Readiness check failed: {e}")
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "unhealthy",
                "database": "disconnected",
                "detail": "Database connectivity check failed"
            }
        )

# Mount API v1 Routers
api_v1_str = settings.API_V1_STR
app.include_router(auth_router, prefix=api_v1_str)
app.include_router(businesses_router, prefix=api_v1_str)
app.include_router(webhooks_router, prefix=api_v1_str)
app.include_router(conversations_router, prefix=api_v1_str)
app.include_router(customers_router, prefix=api_v1_str)
app.include_router(leads_router, prefix=api_v1_str)
app.include_router(enquiries_router, prefix=api_v1_str)
app.include_router(knowledge_router, prefix=api_v1_str)
app.include_router(rules_router, prefix=api_v1_str)
app.include_router(knowledge_gaps_router, prefix=api_v1_str)
app.include_router(analytics_router, prefix=api_v1_str)
app.include_router(testing_sandbox_router, prefix=api_v1_str)
app.include_router(team_router, prefix=api_v1_str)

if __name__ == "__main__":
    import uvicorn
    import os
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, reload=False)
