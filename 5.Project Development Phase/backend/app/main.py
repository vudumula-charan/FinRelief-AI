import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.config import get_settings
from app.database import init_db, SessionLocal
from app.models import User
from app.security import get_password_hash
from app.routers import auth, borrowers, loans, dashboard, ai, negotiation, financial

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up FinRelief AI...")
    init_db()
    if settings.FIRST_SUPERUSER_EMAIL and settings.FIRST_SUPERUSER_PASSWORD:
        db = SessionLocal()
        try:
            admin = db.query(User).filter(User.email == settings.FIRST_SUPERUSER_EMAIL).first()
            if not admin:
                admin = User(
                    email=settings.FIRST_SUPERUSER_EMAIL,
                    full_name="Admin User",
                    hashed_password=get_password_hash(settings.FIRST_SUPERUSER_PASSWORD),
                    role="admin",
                )
                db.add(admin)
                db.commit()
                logger.info("Default admin user created.")
        finally:
            db.close()
    yield
    logger.info("Shutting down FinRelief AI...")


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description=settings.DESCRIPTION,
    docs_url="/docs" if not settings.is_production else None,
    redoc_url="/redoc" if not settings.is_production else None,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled exception: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )


app.include_router(auth.router)
app.include_router(borrowers.router)
app.include_router(loans.router)
app.include_router(dashboard.router)
app.include_router(ai.router)
app.include_router(negotiation.router)
app.include_router(financial.router)


@app.get("/api/health")
def health_check():
    return {"status": "healthy", "version": settings.VERSION}


@app.get("/")
def root():
    return {
        "name": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "docs": "/docs",
    }
