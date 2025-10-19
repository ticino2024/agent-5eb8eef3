"""Article API routes."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_active_user
from app.db.base import get_db
from app.models.user import User
from app.schemas.article import Article, ArticleCreate, ArticleUpdate, ArticleWithAuthor
from app.services.article_service import ArticleService

router = APIRouter(prefix="/articles", tags=["Articles"])


@router.get("/", response_model=List[Article])
async def get_articles(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    published_only: bool = Query(True),
    db: Session = Depends(get_db),
):
    """Get list of articles."""
    articles = ArticleService.get_articles(db, skip=skip, limit=limit, published_only=published_only)
    return articles


@router.get("/search", response_model=List[Article])
async def search_articles(
    query: str = Query(..., min_length=1),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Search articles by title or content."""
    articles = ArticleService.search_articles(db, query=query, skip=skip, limit=limit)
    return articles


@router.get("/{article_id}", response_model=ArticleWithAuthor)
async def get_article(article_id: int, db: Session = Depends(get_db)):
    """Get article by ID."""
    article = ArticleService.get_article(db, article_id=article_id)
    if not article:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Article not found",
        )
    
    return {
        **article.__dict__,
        "author_username": article.author.username,
        "author_email": article.author.email,
    }


@router.get("/slug/{slug}", response_model=ArticleWithAuthor)
async def get_article_by_slug(slug: str, db: Session = Depends(get_db)):
    """Get article by slug."""
    article = ArticleService.get_article_by_slug(db, slug=slug)
    if not article:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Article not found",
        )
    
    return {
        **article.__dict__,
        "author_username": article.author.username,
        "author_email": article.author.email,
    }


@router.post("/", response_model=Article, status_code=status.HTTP_201_CREATED)
async def create_article(
    article: ArticleCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Create a new article."""
    db_article = ArticleService.create_article(db=db, article=article, author_id=current_user.id)
    return db_article


@router.put("/{article_id}", response_model=Article)
async def update_article(
    article_id: int,
    article: ArticleUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Update an article."""
    db_article = ArticleService.update_article(
        db=db, article_id=article_id, article_update=article, user_id=current_user.id
    )
    if not db_article:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Article not found or not authorized",
        )
    return db_article


@router.delete("/{article_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_article(
    article_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Delete an article."""
    success = ArticleService.delete_article(db=db, article_id=article_id, user_id=current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Article not found or not authorized",
        )
    return None
