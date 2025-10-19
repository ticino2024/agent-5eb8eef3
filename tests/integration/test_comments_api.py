"""Integration tests for comments API."""

import pytest


def test_create_comment(client, auth_headers):
    """Test comment creation."""
    # Create article first
    article_response = client.post(
        "/api/articles/",
        json={"title": "Test Article", "content": "Content"},
        headers=auth_headers,
    )
    article_id = article_response.json()["id"]
    
    # Create comment
    response = client.post(
        "/api/comments/",
        json={"content": "Great article!", "article_id": article_id},
        headers=auth_headers,
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["content"] == "Great article!"
    assert data["article_id"] == article_id


def test_get_article_comments(client, auth_headers):
    """Test getting comments for an article."""
    # Create article
    article_response = client.post(
        "/api/articles/",
        json={"title": "Test Article", "content": "Content"},
        headers=auth_headers,
    )
    article_id = article_response.json()["id"]
    
    # Create comment
    client.post(
        "/api/comments/",
        json={"content": "Great article!", "article_id": article_id},
        headers=auth_headers,
    )
    
    # Get comments
    response = client.get(f"/api/comments/article/{article_id}")
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["content"] == "Great article!"
    assert "author_username" in data[0]


def test_update_comment(client, auth_headers):
    """Test comment update."""
    # Create article and comment
    article_response = client.post(
        "/api/articles/",
        json={"title": "Test Article", "content": "Content"},
        headers=auth_headers,
    )
    article_id = article_response.json()["id"]
    
    comment_response = client.post(
        "/api/comments/",
        json={"content": "Original comment", "article_id": article_id},
        headers=auth_headers,
    )
    comment_id = comment_response.json()["id"]
    
    # Update comment
    response = client.put(
        f"/api/comments/{comment_id}",
        json={"content": "Updated comment"},
        headers=auth_headers,
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["content"] == "Updated comment"


def test_delete_comment(client, auth_headers):
    """Test comment deletion."""
    # Create article and comment
    article_response = client.post(
        "/api/articles/",
        json={"title": "Test Article", "content": "Content"},
        headers=auth_headers,
    )
    article_id = article_response.json()["id"]
    
    comment_response = client.post(
        "/api/comments/",
        json={"content": "To delete", "article_id": article_id},
        headers=auth_headers,
    )
    comment_id = comment_response.json()["id"]
    
    # Delete comment
    response = client.delete(f"/api/comments/{comment_id}", headers=auth_headers)
    
    assert response.status_code == 204
