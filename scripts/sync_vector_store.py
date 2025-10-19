"""Sync vector store with published articles from database."""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.agent.vector_store import get_vector_store
from app.db.base import SessionLocal
from loguru import logger


def sync_vector_store():
    """Sync all published articles to vector store."""
    
    logger.info("Starting vector store sync...")
    
    db = SessionLocal()
    
    try:
        vector_store = get_vector_store()
        vector_store.sync_database(db)
        
        logger.info("Vector store sync completed successfully!")
        
    except Exception as e:
        logger.error(f"Error syncing vector store: {e}")
        raise
    
    finally:
        db.close()


if __name__ == "__main__":
    sync_vector_store()
