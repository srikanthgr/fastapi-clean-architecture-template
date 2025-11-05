from uuid import UUID

from application.interfaces.auth_service import AuthService
from domain.entities.user import User
from domain.repositories.user_repository import UserRepository
from domain.value_objects.auth import UserCredentials


class CreateUserUseCase:
    """Use case for creating a new user."""

    def __init__(self, user_repository: UserRepository, auth_service: AuthService):
        self.user_repository = user_repository
        self.auth_service = auth_service

    async def execute(self, username: str, email: str, password: str) -> User:
        """Create a new user with hashed password."""
        # Check if user already exists
        existing_user = await self.user_repository.get_by_email(email)
        if existing_user:
            raise ValueError("User with this email already exists")

        existing_username = await self.user_repository.get_by_username(username)
        if existing_username:
            raise ValueError("Username already taken")

        # Hash password
        password_hash = await self.auth_service.hash_password(password)

        # Create user
        user = User(username=username, email=email, password_hash=password_hash)

        return await self.user_repository.create(user)


class AuthenticateUserUseCase:
    """Use case for authenticating a user."""

    def __init__(self, user_repository: UserRepository, auth_service: AuthService):
        self.user_repository = user_repository
        self.auth_service = auth_service

    async def execute(self, credentials: UserCredentials) -> User | None:
        """Authenticate user with email and password."""
        user = await self.user_repository.get_by_email(credentials.email)
        if not user:
            return None

        is_valid = await self.auth_service.verify_password(
            credentials.password, user.password_hash
        )
        if not is_valid:
            return None

        return user


class GetUserUseCase:
    """Use case for getting a user by ID."""

    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    async def execute(self, user_id: UUID) -> User | None:
        """Get user by ID."""
        return await self.user_repository.get_by_id(user_id)


class ListUsersUseCase:
    """Use case for listing users with pagination."""

    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    async def execute(self, skip: int = 0, limit: int = 10) -> list[User]:
        """List users with pagination."""
        return await self.user_repository.list_users(skip, limit)
