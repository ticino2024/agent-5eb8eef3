"""Comment schemas."""

from datetime import datetime

from pydantic import BaseModel


class CommentBase(BaseModel):
    """Base comment schema."""

    content: str


class CommentCreate(CommentBase):
    """Comment creation schema."""

    article_id: int


class CommentUpdate(BaseModel):
    """Comment update schema."""

    content: str


class CommentInDB(CommentBase):
    """Comment in database schema."""

    id: int
    article_id: int
    author_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class Comment(CommentInDB):
    """Comment response schema."""

    pass


class CommentWithAuthor(Comment):
    """Comment with author information."""

    author_username: str
