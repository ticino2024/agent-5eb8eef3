"""Article schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class ArticleBase(BaseModel):
    """Base article schema."""

    title: str
    content: str
    summary: Optional[str] = None


class ArticleCreate(ArticleBase):
    """Article creation schema."""

    pass


class ArticleUpdate(BaseModel):
    """Article update schema."""

    title: Optional[str] = None
    content: Optional[str] = None
    summary: Optional[str] = None
    is_published: Optional[bool] = None


class ArticleInDB(ArticleBase):
    """Article in database schema."""

    id: int
    slug: str
    is_published: bool
    author_id: int
    created_at: datetime
    updated_at: datetime
    published_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class Article(ArticleInDB):
    """Article response schema."""

    pass


class ArticleWithAuthor(Article):
    """Article with author information."""

    author_username: str
    author_email: str
