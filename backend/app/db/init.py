"""Database initialization."""
import logging

from app.db.base import Base, engine
from app.models import (
    user,
    instructor,
    program,
    course,
    section,
    room,
    building,
    time_slot,
    semester,
    schedule,
    conflict,
)

logger = logging.getLogger(__name__)


def init_db():
    """Initialize database tables."""
    logger.info("Initializing database...")
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        raise
