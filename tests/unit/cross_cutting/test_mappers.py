"""
Tests for cross-cutting mappers.
"""

from datetime import datetime
from uuid import uuid4

import pytest

from cross_cutting.mappers.user_mapper import UserMapper
from domain.entities.user import User
from domain.value_objects.auth import UserCredentials


class TestUserMapper:
    """Test cases for UserMapper."""

    @pytest.fixture
    def sample_user(self):
        """Create a sample user for testing."""
        return User(
            id=uuid4(),
            username="testuser",
            email="test@example.com",
            password_hash="hashed_password_123",
            is_active=True,
            created_at=datetime(2023, 1, 1, 12, 0, 0),
        )

    def test_to_response(self, sample_user):
        """Test converting User entity to UserResponse."""
        # Act
        response = UserMapper.to_response(sample_user)

        # Assert
        assert response.id == sample_user.id
        assert response.username == sample_user.username
        assert response.email == sample_user.email
        assert response.is_active == sample_user.is_active
        assert response.created_at == sample_user.created_at.isoformat()

    def test_to_responses(self, sample_user):
        """Test converting list of User entities to UserResponse list."""
        # Arrange
        users = [sample_user, sample_user]

        # Act
        responses = UserMapper.to_responses(users)

        # Assert
        assert len(responses) == 2
        for response in responses:
            assert response.id == sample_user.id
            assert response.username == sample_user.username
            assert response.email == sample_user.email
            assert response.is_active == sample_user.is_active
            assert response.created_at == sample_user.created_at.isoformat()

    def test_to_responses_empty_list(self):
        """Test converting empty list of users."""
        # Act
        responses = UserMapper.to_responses([])

        # Assert
        assert responses == []

    def test_to_credentials(self):
        """Test converting email and password to UserCredentials."""
        # Arrange
        email = "test@example.com"
        password = "TestPassword123"

        # Act
        credentials = UserMapper.to_credentials(email, password)

        # Assert
        assert isinstance(credentials, UserCredentials)
        assert credentials.email == email
        assert credentials.password == password

    def test_to_entity_data(self):
        """Test converting user data to entity creation data."""
        # Arrange
        username = "testuser"
        email = "test@example.com"
        password_hash = "hashed_password_123"

        # Act
        data = UserMapper.to_entity_data(username, email, password_hash)

        # Assert
        assert data == {
            "username": username,
            "email": email,
            "password_hash": password_hash,
        }

    def test_mapper_immutability(self, sample_user):
        """Test that mapper doesn't modify original entities."""
        # Arrange
        original_username = sample_user.username
        original_email = sample_user.email

        # Act
        response = UserMapper.to_response(sample_user)

        # Assert
        assert sample_user.username == original_username
        assert sample_user.email == original_email
        assert response.username == original_username
        assert response.email == original_email

    def test_mapper_with_different_user_states(self):
        """Test mapper with different user states."""
        # Arrange
        active_user = User(
            id=uuid4(),
            username="active_user",
            email="active@example.com",
            password_hash="hash1",
            is_active=True,
            created_at=datetime(2023, 1, 1, 12, 0, 0),
        )

        inactive_user = User(
            id=uuid4(),
            username="inactive_user",
            email="inactive@example.com",
            password_hash="hash2",
            is_active=False,
            created_at=datetime(2023, 1, 2, 12, 0, 0),
        )

        # Act
        active_response = UserMapper.to_response(active_user)
        inactive_response = UserMapper.to_response(inactive_user)

        # Assert
        assert active_response.is_active is True
        assert inactive_response.is_active is False
        assert active_response.username == "active_user"
        assert inactive_response.username == "inactive_user"

    def test_mapper_with_updated_at(self):
        """Test mapper with user that has updated_at timestamp."""
        # Arrange
        user = User(
            id=uuid4(),
            username="testuser",
            email="test@example.com",
            password_hash="hash",
            is_active=True,
            created_at=datetime(2023, 1, 1, 12, 0, 0),
            updated_at=datetime(2023, 1, 2, 12, 0, 0),
        )

        # Act
        response = UserMapper.to_response(user)

        # Assert
        assert response.id == user.id
        assert response.username == user.username
        assert response.email == user.email
        assert response.is_active == user.is_active
        assert response.created_at == user.created_at.isoformat()
        # Note: updated_at is not included in UserResponse, which is correct

    def test_credentials_validation(self):
        """Test that credentials created by mapper are valid."""
        # Arrange
        email = "test@example.com"
        password = "TestPassword123"

        # Act
        credentials = UserMapper.to_credentials(email, password)

        # Assert
        # This should not raise any validation errors
        assert credentials.email == email
        assert credentials.password == password

        # Test that the credentials can be used in domain operations
        assert isinstance(credentials, UserCredentials)
