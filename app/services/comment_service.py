"""Comment service for business logic."""

from typing import List, Optional

from sqlalchemy.orm import Session

from app.models.comment import Comment
from app.schemas.comment import CommentCreate, CommentUpdate


class CommentService:
    """Comment service class."""

    @staticmethod
    def get_comment(db: Session, comment_id: int) -> Optional[Comment]:
        """Get comment by ID."""
        return db.query(Comment).filter(Comment.id == comment_id).first()

    @staticmethod
    def get_comments_by_article(
        db: Session, article_id: int, skip: int = 0, limit: int = 100
    ) -> List[Comment]:
        """Get comments for an article."""
        return (
            db.query(Comment)
            .filter(Comment.article_id == article_id)
            .order_by(Comment.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    @staticmethod
    def create_comment(db: Session, comment: CommentCreate, author_id: int) -> Comment:
        """Create a new comment."""
        db_comment = Comment(
            content=comment.content,
            article_id=comment.article_id,
            author_id=author_id,
        )
        db.add(db_comment)
        db.commit()
        db.refresh(db_comment)
        return db_comment

    @staticmethod
    def update_comment(
        db: Session, comment_id: int, comment_update: CommentUpdate, user_id: int
    ) -> Optional[Comment]:
        """Update comment."""
        db_comment = db.query(Comment).filter(Comment.id == comment_id).first()
        if not db_comment or db_comment.author_id != user_id:
            return None

        db_comment.content = comment_update.content
        db.commit()
        db.refresh(db_comment)
        return db_comment

    @staticmethod
    def delete_comment(db: Session, comment_id: int, user_id: int) -> bool:
        """Delete comment."""
        db_comment = db.query(Comment).filter(Comment.id == comment_id).first()
        if not db_comment or db_comment.author_id != user_id:
            return False
        db.delete(db_comment)
        db.commit()
        return True
