"""Main FastAPI application for RAG Chatbot"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from loguru import logger
import sys

from app.config import settings
from app.database import init_db, test_connection, check_pgvector_extension
from app.routers import chat, documents
from app.models import HealthResponse

# Configure logging
logger.remove()
logger.add(
    sys.stdout,
    colorize=True,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> | <level>{message}</level>",
    level="INFO" if not settings.DEBUG else "DEBUG"
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan events - startup and shutdown
    """
    # Startup
    logger.info("Starting RAG Chatbot API...")
    logger.info(f"App: {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"Debug mode: {settings.DEBUG}")
    logger.info(f"OpenAI Model: {settings.OPENAI_CHAT_MODEL}")
    logger.info(f"Embedding Model: {settings.OPENAI_EMBEDDING_MODEL}")

    try:
        init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        logger.warning("API will start but database operations will fail")

    yield

    # Shutdown
    logger.info("Shutting down RAG Chatbot API...")


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
    # RAG Chatbot API with Persian Support

    A complete RAG (Retrieval-Augmented Generation) chatbot system that combines:
    - **Document RAG**: Query Persian PDF documents with semantic search
    - **Database Tools**: Execute predefined queries on PostgreSQL database
    - **Conversation Memory**: Maintains context across chat sessions

    ## Features
    - 🇮🇷 Full Persian language support
    - 📄 PDF document processing and embedding
    - 🔍 Semantic search using pgvector
    - 🛠️ Predefined database tools (inventory, products)
    - 💬 Conversation memory
    - 🤖 GPT-4o-mini powered responses

    ## Endpoints
    - `/api/chat` - Chat with the bot
    - `/api/documents` - Manage documents
    - `/health` - Health check
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change to specific origins in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "error": str(exc)}
    )


# Include routers
app.include_router(chat.router)
app.include_router(documents.router)


# Health check endpoint
@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """
    Check API health status and database connectivity.
    """
    db_connected = test_connection()
    pgvector_enabled = check_pgvector_extension() if db_connected else False

    return HealthResponse(
        status="healthy" if db_connected else "degraded",
        app_name=settings.APP_NAME,
        version=settings.APP_VERSION,
        database_connected=db_connected,
        pgvector_enabled=pgvector_enabled
    )


# Root endpoint
@app.get("/", tags=["Root"])
async def root():
    """
    API root endpoint with welcome message.
    """
    return {
        "message": "به سیستم چت‌بات RAG خوش آمدید! / Welcome to RAG Chatbot API!",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "health": "/health"
    }


# For development - run with: uvicorn app.main:app --reload
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
