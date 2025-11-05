"""
Tests for user repository implementations in the infrastructure layer.
"""

from uuid import uuid4

import pytest

from domain.entities.user import User
from infrastructure.repositories.user_repository_impl import (
    InMemoryUserRepository,
)


class TestInMemoryUserRepository:
    """Test cases for InMemoryUserRepository."""

    @pytest.fixture
    def repository(self):
        """Create an InMemoryUserRepository instance."""
        return InMemoryUserRepository()

    @pytest.mark.asyncio
    async def test_create_user(self, repository, fake):
        """Test creating a user."""
        # Arrange
        user = User(
            username=fake.user_name(),
            email=fake.email(),
            password_hash="hashed_password_123",
        )

        # Act
        result = await repository.create(user)

        # Assert
        assert result == user
        assert await repository.get_by_id(user.id) == user
        assert await repository.get_by_email(user.email) == user
        assert await repository.get_by_username(user.username) == user

    @pytest.mark.asyncio
    async def test_get_user_by_id(self, repository, sample_user):
        """Test getting a user by ID."""
        # Arrange
        await repository.create(sample_user)

        # Act
        result = await repository.get_by_id(sample_user.id)

        # Assert
        assert result == sample_user

    @pytest.mark.asyncio
    async def test_get_user_by_id_not_found(self, repository):
        """Test getting a user by ID when not found."""
        # Arrange
        user_id = uuid4()

        # Act
        result = await repository.get_by_id(user_id)

        # Assert
        assert result is None

    @pytest.mark.asyncio
    async def test_get_user_by_email(self, repository, sample_user):
        """Test getting a user by email."""
        # Arrange
        await repository.create(sample_user)

        # Act
        result = await repository.get_by_email(sample_user.email)

        # Assert
        assert result == sample_user

    @pytest.mark.asyncio
    async def test_get_user_by_email_not_found(self, repository, fake):
        """Test getting a user by email when not found."""
        # Arrange
        email = fake.email()

        # Act
        result = await repository.get_by_email(email)

        # Assert
        assert result is None

    @pytest.mark.asyncio
    async def test_get_user_by_username(self, repository, sample_user):
        """Test getting a user by username."""
        # Arrange
        await repository.create(sample_user)

        # Act
        result = await repository.get_by_username(sample_user.username)

        # Assert
        assert result == sample_user

    @pytest.mark.asyncio
    async def test_get_user_by_username_not_found(self, repository, fake):
        """Test getting a user by username when not found."""
        # Arrange
        username = fake.user_name()

        # Act
        result = await repository.get_by_username(username)

        # Assert
        assert result is None

    @pytest.mark.asyncio
    async def test_update_user(self, repository, sample_user):
        """Test updating a user."""
        # Arrange
        await repository.create(sample_user)
        updated_user = User(
            id=sample_user.id,
            username="updated_username",
            email="updated@example.com",
            password_hash="updated_hash",
            is_active=False,
        )

        # Act
        result = await repository.update(updated_user)

        # Assert
        assert result == updated_user
        assert await repository.get_by_id(sample_user.id) == updated_user
        assert await repository.get_by_email("updated@example.com") == updated_user
        assert await repository.get_by_username("updated_username") == updated_user

    @pytest.mark.asyncio
    async def test_delete_user(self, repository, sample_user):
        """Test deleting a user."""
        # Arrange
        await repository.create(sample_user)

        # Act
        result = await repository.delete(sample_user.id)

        # Assert
        assert result is True
        assert await repository.get_by_id(sample_user.id) is None
        assert await repository.get_by_email(sample_user.email) is None
        assert await repository.get_by_username(sample_user.username) is None

    @pytest.mark.asyncio
    async def test_delete_user_not_found(self, repository):
        """Test deleting a user that doesn't exist."""
        # Arrange
        user_id = uuid4()

        # Act
        result = await repository.delete(user_id)

        # Assert
        assert result is False

    @pytest.mark.asyncio
    async def test_list_users(self, repository, multiple_users):
        """Test listing users with pagination."""
        # Arrange
        for user in multiple_users:
            await repository.create(user)

        # Act
        result = await repository.list_users(skip=0, limit=3)

        # Assert
        assert len(result) == 3
        assert all(user in multiple_users for user in result)

    @pytest.mark.asyncio
    async def test_list_users_with_skip(self, repository, multiple_users):
        """Test listing users with skip parameter."""
        # Arrange
        for user in multiple_users:
            await repository.create(user)

        # Act
        result = await repository.list_users(skip=2, limit=2)

        # Assert
        assert len(result) == 2

    @pytest.mark.asyncio
    async def test_list_users_empty(self, repository):
        """Test listing users when repository is empty."""
        # Act
        result = await repository.list_users()

        # Assert
        assert result == []

    @pytest.mark.asyncio
    async def test_list_users_limit_exceeds_available(self, repository, multiple_users):
        """Test listing users when limit exceeds available users."""
        # Arrange
        for user in multiple_users:
            await repository.create(user)

        # Act
        result = await repository.list_users(skip=0, limit=10)

        # Assert
        assert len(result) == len(multiple_users)

    @pytest.mark.asyncio
    async def test_repository_isolation(self, repository, fake):
        """Test that repository instances are isolated."""
        # Arrange
        repo1 = InMemoryUserRepository()
        repo2 = InMemoryUserRepository()

        user1 = User(username="user1", email="user1@example.com", password_hash="hash1")
        user2 = User(username="user2", email="user2@example.com", password_hash="hash2")

        # Act
        await repo1.create(user1)
        await repo2.create(user2)

        # Assert
        assert await repo1.get_by_id(user1.id) == user1
        assert await repo1.get_by_id(user2.id) is None
        assert await repo2.get_by_id(user1.id) is None
        assert await repo2.get_by_id(user2.id) == user2
