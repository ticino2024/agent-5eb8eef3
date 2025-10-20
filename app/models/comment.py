"""Comment database model."""

from sqlalchemy import Column, String, Text, ForeignKey
from sqlalchemy.orm import relationship

from app.db.base import Base


class Comment(Base):
    """Comment model."""

    __tablename__ = "comments"

    id = Column(String, primary_key=True, index=True)
    content = Column(Text, nullable=False)
    article_id = Column(String, ForeignKey("articles.id", ondelete="CASCADE"), nullable=False, index=True)
    author_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(String, nullable=False)
    updated_at = Column(String, nullable=True)
    is_active = Column(String, default="true", nullable=False)

    # Relationships
    article = relationship("Article", back_populates="comments")
    author = relationship("User", back_populates="comments")
