"""Article service for business logic."""

from datetime import datetime
from typing import List, Optional

from sqlalchemy.orm import Session

from app.models.article import Article
from app.schemas.article import ArticleCreate, ArticleUpdate
from app.utils.slug import create_slug


class ArticleService:
    """Article service class."""

    @staticmethod
    def get_article(db: Session, article_id: int) -> Optional[Article]:
        """Get article by ID."""
        return db.query(Article).filter(Article.id == article_id).first()

    @staticmethod
    def get_article_by_slug(db: Session, slug: str) -> Optional[Article]:
        """Get article by slug."""
        return db.query(Article).filter(Article.slug == slug).first()

    @staticmethod
    def get_articles(
        db: Session, skip: int = 0, limit: int = 100, published_only: bool = False
    ) -> List[Article]:
        """Get list of articles."""
        query = db.query(Article)
        if published_only:
            query = query.filter(Article.is_published == True)
        return query.order_by(Article.created_at.desc()).offset(skip).limit(limit).all()

    @staticmethod
    def get_articles_by_author(
        db: Session, author_id: int, skip: int = 0, limit: int = 100
    ) -> List[Article]:
        """Get articles by author."""
        return (
            db.query(Article)
            .filter(Article.author_id == author_id)
            .order_by(Article.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    @staticmethod
    def create_article(db: Session, article: ArticleCreate, author_id: int) -> Article:
        """Create a new article."""
        slug = create_slug(article.title)
        
        # Ensure slug is unique
        base_slug = slug
        counter = 1
        while db.query(Article).filter(Article.slug == slug).first():
            slug = f"{base_slug}-{counter}"
            counter += 1

        db_article = Article(
            title=article.title,
            content=article.content,
            summary=article.summary,
            slug=slug,
            author_id=author_id,
        )
        db.add(db_article)
        db.commit()
        db.refresh(db_article)
        return db_article

    @staticmethod
    def update_article(
        db: Session, article_id: int, article_update: ArticleUpdate, user_id: int
    ) -> Optional[Article]:
        """Update article."""
        db_article = db.query(Article).filter(Article.id == article_id).first()
        if not db_article or db_article.author_id != user_id:
            return None

        update_data = article_update.model_dump(exclude_unset=True)
        
        # Update slug if title changed
        if "title" in update_data:
            update_data["slug"] = create_slug(update_data["title"])

        # Set published_at when publishing
        if update_data.get("is_published") and not db_article.is_published:
            update_data["published_at"] = datetime.utcnow()

        for field, value in update_data.items():
            setattr(db_article, field, value)

        db.commit()
        db.refresh(db_article)
        return db_article

    @staticmethod
    def delete_article(db: Session, article_id: int, user_id: int) -> bool:
        """Delete article."""
        db_article = db.query(Article).filter(Article.id == article_id).first()
        if not db_article or db_article.author_id != user_id:
            return False
        db.delete(db_article)
        db.commit()
        return True

    @staticmethod
    def search_articles(db: Session, query: str, skip: int = 0, limit: int = 100) -> List[Article]:
        """Search articles by title or content."""
        search_query = f"%{query}%"
        return (
            db.query(Article)
            .filter(
                (Article.title.ilike(search_query)) | (Article.content.ilike(search_query))
            )
            .filter(Article.is_published == True)
            .order_by(Article.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )
