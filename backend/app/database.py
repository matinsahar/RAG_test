"""Database connections and session management"""

from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator
from app.config import settings
from loguru import logger

# Create SQLAlchemy engine
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
    echo=settings.DEBUG
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for ORM models
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """
    Dependency function to get database session.
    Yields a database session and ensures it's closed after use.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_connection() -> bool:
    """Test database connection"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            logger.info("Database connection successful")
            return True
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        return False


def check_pgvector_extension() -> bool:
    """Check if pgvector extension is installed"""
    try:
        with engine.connect() as conn:
            result = conn.execute(
                text("SELECT EXISTS(SELECT 1 FROM pg_extension WHERE extname = 'vector')")
            )
            exists = result.scalar()
            if exists:
                logger.info("pgvector extension is installed")
            else:
                logger.warning("pgvector extension is NOT installed")
            return exists
    except Exception as e:
        logger.error(f"Error checking pgvector extension: {e}")
        return False


def init_db():
    """Initialize database - check connections and extensions"""
    logger.info("Initializing database...")

    # Test connection
    if not test_connection():
        raise Exception("Failed to connect to database")

    # Check pgvector
    if not check_pgvector_extension():
        logger.warning(
            "pgvector extension not found. "
            "Please run 'CREATE EXTENSION vector;' in your database"
        )

    logger.info("Database initialized successfully")
