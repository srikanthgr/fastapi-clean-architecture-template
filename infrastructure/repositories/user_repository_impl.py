from uuid import UUID

from domain.entities.user import User
from domain.repositories.user_repository import UserRepository


class InMemoryUserRepository(UserRepository):
    """In-memory implementation of UserRepository for development/testing."""

    def __init__(self):
        self._users: dict[UUID, User] = {}
        self._email_index: dict[str, UUID] = {}
        self._username_index: dict[str, UUID] = {}

    async def create(self, user: User) -> User:
        """Create a new user."""
        self._users[user.id] = user
        self._email_index[user.email] = user.id
        self._username_index[user.username] = user.id
        return user

    async def get_by_id(self, user_id: UUID) -> User | None:
        """Get user by ID."""
        return self._users.get(user_id)

    async def get_by_email(self, email: str) -> User | None:
        """Get user by email."""
        user_id = self._email_index.get(email)
        if user_id:
            return self._users.get(user_id)
        return None

    async def get_by_username(self, username: str) -> User | None:
        """Get user by username."""
        user_id = self._username_index.get(username)
        if user_id:
            return self._users.get(user_id)
        return None

    async def update(self, user: User) -> User:
        """Update an existing user."""
        if user.id in self._users:
            self._users[user.id] = user
            self._email_index[user.email] = user.id
            self._username_index[user.username] = user.id
        return user

    async def delete(self, user_id: UUID) -> bool:
        """Delete a user by ID."""
        if user_id in self._users:
            user = self._users[user_id]
            del self._users[user_id]
            self._email_index.pop(user.email, None)
            self._username_index.pop(user.username, None)
            return True
        return False

    async def list_users(self, skip: int = 0, limit: int = 10) -> list[User]:
        """List users with pagination."""
        users = list(self._users.values())
        return users[skip : skip + limit]


class SQLUserRepository(UserRepository):
    """SQL implementation of UserRepository."""

    def __init__(self, db_session):
        self.db_session = db_session

    async def create(self, user: User) -> User:
        """Create a new user."""
        # Implementation would use SQLAlchemy or similar ORM
        # This is a placeholder

    async def get_by_id(self, user_id: UUID) -> User | None:
        """Get user by ID."""
        # Implementation would use SQLAlchemy or similar ORM
        # This is a placeholder

    async def get_by_email(self, email: str) -> User | None:
        """Get user by email."""
        # Implementation would use SQLAlchemy or similar ORM
        # This is a placeholder

    async def get_by_username(self, username: str) -> User | None:
        """Get user by username."""
        # Implementation would use SQLAlchemy or similar ORM
        # This is a placeholder

    async def update(self, user: User) -> User:
        """Update an existing user."""
        # Implementation would use SQLAlchemy or similar ORM
        # This is a placeholder

    async def delete(self, user_id: UUID) -> bool:
        """Delete a user by ID."""
        # Implementation would use SQLAlchemy or similar ORM
        # This is a placeholder

    async def list_users(self, skip: int = 0, limit: int = 10) -> list[User]:
        """List users with pagination."""
        # Implementation would use SQLAlchemy or similar ORM
        # This is a placeholder
