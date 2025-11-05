from abc import ABC, abstractmethod
from uuid import UUID

from domain.entities.user import User


class UserRepository(ABC):
    """Abstract repository interface for User entity."""

    @abstractmethod
    async def create(self, user: User) -> User:
        """Create a new user."""

    @abstractmethod
    async def get_by_id(self, user_id: UUID) -> User | None:
        """Get user by ID."""

    @abstractmethod
    async def get_by_email(self, email: str) -> User | None:
        """Get user by email."""

    @abstractmethod
    async def get_by_username(self, username: str) -> User | None:
        """Get user by username."""

    @abstractmethod
    async def update(self, user: User) -> User:
        """Update an existing user."""

    @abstractmethod
    async def delete(self, user_id: UUID) -> bool:
        """Delete a user by ID."""

    @abstractmethod
    async def list_users(self, skip: int = 0, limit: int = 10) -> list[User]:
        """List users with pagination."""
