"""Unit tests for article service."""

import pytest

from app.schemas.article import ArticleCreate, ArticleUpdate
from app.services.article_service import ArticleService


def test_create_article(db_session, test_user):
    """Test article creation."""
    article_data = ArticleCreate(
        title="Test Article",
        content="This is test content.",
        summary="Test summary",
    )
    
    article = ArticleService.create_article(db_session, article_data, test_user.id)
    
    assert article.id is not None
    assert article.title == "Test Article"
    assert article.content == "This is test content."
    assert article.slug == "test-article"
    assert article.author_id == test_user.id
    assert article.is_published is False


def test_get_article(db_session, test_user):
    """Test getting article by ID."""
    article_data = ArticleCreate(
        title="Test Article",
        content="Content",
    )
    
    created_article = ArticleService.create_article(db_session, article_data, test_user.id)
    
    article = ArticleService.get_article(db_session, created_article.id)
    
    assert article is not None
    assert article.id == created_article.id


def test_get_article_by_slug(db_session, test_user):
    """Test getting article by slug."""
    article_data = ArticleCreate(
        title="Test Article",
        content="Content",
    )
    
    created_article = ArticleService.create_article(db_session, article_data, test_user.id)
    
    article = ArticleService.get_article_by_slug(db_session, "test-article")
    
    assert article is not None
    assert article.id == created_article.id
    assert article.slug == "test-article"


def test_update_article(db_session, test_user):
    """Test article update."""
    article_data = ArticleCreate(
        title="Original Title",
        content="Original content",
    )
    
    article = ArticleService.create_article(db_session, article_data, test_user.id)
    
    update_data = ArticleUpdate(
        title="Updated Title",
        is_published=True,
    )
    
    updated_article = ArticleService.update_article(
        db_session, article.id, update_data, test_user.id
    )
    
    assert updated_article is not None
    assert updated_article.title == "Updated Title"
    assert updated_article.is_published is True
    assert updated_article.published_at is not None


def test_delete_article(db_session, test_user):
    """Test article deletion."""
    article_data = ArticleCreate(
        title="To Delete",
        content="Content",
    )
    
    article = ArticleService.create_article(db_session, article_data, test_user.id)
    
    success = ArticleService.delete_article(db_session, article.id, test_user.id)
    
    assert success is True
    
    deleted_article = ArticleService.get_article(db_session, article.id)
    assert deleted_article is None


def test_search_articles(db_session, test_user):
    """Test article search."""
    # Create test articles
    ArticleService.create_article(
        db_session,
        ArticleCreate(title="Python Tutorial", content="Learn Python programming"),
        test_user.id,
    )
    
    article2 = ArticleService.create_article(
        db_session,
        ArticleCreate(title="JavaScript Guide", content="Learn JavaScript"),
        test_user.id,
    )
    
    # Publish second article
    ArticleService.update_article(
        db_session,
        article2.id,
        ArticleUpdate(is_published=True),
        test_user.id,
    )
    
    # Search for "JavaScript"
    results = ArticleService.search_articles(db_session, "JavaScript")
    
    assert len(results) == 1
    assert results[0].title == "JavaScript Guide"
