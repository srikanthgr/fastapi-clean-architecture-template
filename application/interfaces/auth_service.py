from abc import ABC, abstractmethod

from domain.entities.user import User
from domain.value_objects.auth import Token, UserCredentials


class AuthService(ABC):
    """Abstract interface for authentication service."""

    @abstractmethod
    async def authenticate_user(self, credentials: UserCredentials) -> Token | None:
        """Authenticate user and return token if valid."""

    @abstractmethod
    async def hash_password(self, password: str) -> str:
        """Hash a password."""

    @abstractmethod
    async def verify_password(self, password: str, hashed_password: str) -> bool:
        """Verify a password against its hash."""

    @abstractmethod
    async def create_token(self, user: User) -> Token:
        """Create an authentication token for a user."""

    @abstractmethod
    async def verify_token(self, token: str) -> User | None:
        """Verify a token and return the associated user."""
