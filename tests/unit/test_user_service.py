"""Unit tests for user service."""

import pytest

from app.schemas.user import UserCreate, UserUpdate
from app.services.user_service import UserService


def test_create_user(db_session):
    """Test user creation."""
    user_data = UserCreate(
        email="newuser@example.com",
        username="newuser",
        password="password123",
        full_name="New User",
    )
    
    user = UserService.create_user(db_session, user_data)
    
    assert user.id is not None
    assert user.email == "newuser@example.com"
    assert user.username == "newuser"
    assert user.full_name == "New User"
    assert user.is_active is True
    assert user.hashed_password != "password123"


def test_get_user_by_email(db_session, test_user):
    """Test getting user by email."""
    user = UserService.get_user_by_email(db_session, test_user.email)
    
    assert user is not None
    assert user.id == test_user.id
    assert user.email == test_user.email


def test_get_user_by_username(db_session, test_user):
    """Test getting user by username."""
    user = UserService.get_user_by_username(db_session, test_user.username)
    
    assert user is not None
    assert user.id == test_user.id
    assert user.username == test_user.username


def test_authenticate_user_success(db_session, test_user):
    """Test successful user authentication."""
    user = UserService.authenticate_user(db_session, test_user.username, "testpassword123")
    
    assert user is not None
    assert user.id == test_user.id


def test_authenticate_user_wrong_password(db_session, test_user):
    """Test authentication with wrong password."""
    user = UserService.authenticate_user(db_session, test_user.username, "wrongpassword")
    
    assert user is None


def test_update_user(db_session, test_user):
    """Test user update."""
    update_data = UserUpdate(full_name="Updated Name")
    
    updated_user = UserService.update_user(db_session, test_user.id, update_data)
    
    assert updated_user is not None
    assert updated_user.full_name == "Updated Name"
    assert updated_user.email == test_user.email
