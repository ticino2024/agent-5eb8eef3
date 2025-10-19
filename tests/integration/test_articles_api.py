"""Integration tests for articles API."""

import pytest


def test_create_article(client, auth_headers):
    """Test article creation."""
    response = client.post(
        "/api/articles/",
        json={
            "title": "Test Article",
            "content": "This is test content.",
            "summary": "Test summary",
        },
        headers=auth_headers,
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Article"
    assert data["slug"] == "test-article"
    assert data["is_published"] is False


def test_create_article_unauthorized(client):
    """Test article creation without authentication."""
    response = client.post(
        "/api/articles/",
        json={
            "title": "Test Article",
            "content": "Content",
        },
    )
    
    assert response.status_code == 401


def test_get_articles(client, auth_headers):
    """Test getting articles list."""
    # Create a test article
    client.post(
        "/api/articles/",
        json={"title": "Test Article", "content": "Content"},
        headers=auth_headers,
    )
    
    response = client.get("/api/articles/")
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_get_article_by_id(client, auth_headers):
    """Test getting article by ID."""
    # Create article
    create_response = client.post(
        "/api/articles/",
        json={"title": "Test Article", "content": "Content"},
        headers=auth_headers,
    )
    article_id = create_response.json()["id"]
    
    # Get article
    response = client.get(f"/api/articles/{article_id}")
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == article_id
    assert "author_username" in data


def test_update_article(client, auth_headers):
    """Test article update."""
    # Create article
    create_response = client.post(
        "/api/articles/",
        json={"title": "Original Title", "content": "Content"},
        headers=auth_headers,
    )
    article_id = create_response.json()["id"]
    
    # Update article
    response = client.put(
        f"/api/articles/{article_id}",
        json={"title": "Updated Title", "is_published": True},
        headers=auth_headers,
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Title"
    assert data["is_published"] is True


def test_delete_article(client, auth_headers):
    """Test article deletion."""
    # Create article
    create_response = client.post(
        "/api/articles/",
        json={"title": "To Delete", "content": "Content"},
        headers=auth_headers,
    )
    article_id = create_response.json()["id"]
    
    # Delete article
    response = client.delete(f"/api/articles/{article_id}", headers=auth_headers)
    
    assert response.status_code == 204
    
    # Verify deletion
    get_response = client.get(f"/api/articles/{article_id}")
    assert get_response.status_code == 404


def test_search_articles(client, auth_headers):
    """Test article search."""
    # Create and publish article
    create_response = client.post(
        "/api/articles/",
        json={"title": "Python Programming", "content": "Learn Python"},
        headers=auth_headers,
    )
    article_id = create_response.json()["id"]
    
    # Publish it
    client.put(
        f"/api/articles/{article_id}",
        json={"is_published": True},
        headers=auth_headers,
    )
    
    # Search
    response = client.get("/api/articles/search?query=Python")
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0
    assert any("Python" in article["title"] for article in data)
