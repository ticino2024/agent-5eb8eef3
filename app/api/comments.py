"""Comment API routes."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_active_user
from app.db.base import get_db
from app.models.user import User
from app.schemas.comment import Comment, CommentCreate, CommentUpdate, CommentWithAuthor
from app.services.comment_service import CommentService

router = APIRouter(prefix="/comments", tags=["Comments"])


@router.get("/article/{article_id}", response_model=List[CommentWithAuthor])
async def get_article_comments(
    article_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Get comments for an article."""
    comments = CommentService.get_comments_by_article(
        db, article_id=article_id, skip=skip, limit=limit
    )
    
    result = []
    for comment in comments:
        result.append({
            **comment.__dict__,
            "author_username": comment.author.username,
        })
    
    return result


@router.post("/", response_model=Comment, status_code=status.HTTP_201_CREATED)
async def create_comment(
    comment: CommentCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Create a new comment."""
    db_comment = CommentService.create_comment(db=db, comment=comment, author_id=current_user.id)
    return db_comment


@router.put("/{comment_id}", response_model=Comment)
async def update_comment(
    comment_id: int,
    comment: CommentUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Update a comment."""
    db_comment = CommentService.update_comment(
        db=db, comment_id=comment_id, comment_update=comment, user_id=current_user.id
    )
    if not db_comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found or not authorized",
        )
    return db_comment


@router.delete("/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_comment(
    comment_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Delete a comment."""
    success = CommentService.delete_comment(db=db, comment_id=comment_id, user_id=current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found or not authorized",
        )
    return None
