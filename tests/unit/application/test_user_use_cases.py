"""
Tests for user use cases in the application layer.
"""

from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

from application.use_cases.user_use_cases import (
    AuthenticateUserUseCase,
    CreateUserUseCase,
    GetUserUseCase,
    ListUsersUseCase,
)
from domain.entities.user import User
from domain.value_objects.auth import UserCredentials


class TestCreateUserUseCase:
    """Test cases for CreateUserUseCase."""

    @pytest.fixture
    def mock_user_repository(self):
        """Create a mock user repository."""
        return AsyncMock()

    @pytest.fixture
    def mock_auth_service(self):
        """Create a mock auth service."""
        return AsyncMock()

    @pytest.fixture
    def create_user_use_case(self, mock_user_repository, mock_auth_service):
        """Create a CreateUserUseCase instance with mocked dependencies."""
        return CreateUserUseCase(mock_user_repository, mock_auth_service)

    @pytest.mark.asyncio
    async def test_create_user_success(
        self, create_user_use_case, mock_user_repository, mock_auth_service, fake
    ):
        """Test successful user creation."""
        # Arrange
        username = fake.user_name()
        email = fake.email()
        password = "TestPassword123"
        hashed_password = "hashed_password_123"

        mock_auth_service.hash_password.return_value = hashed_password
        mock_user_repository.get_by_email.return_value = None
        mock_user_repository.get_by_username.return_value = None

        expected_user = User(
            username=username, email=email, password_hash=hashed_password
        )
        mock_user_repository.create.return_value = expected_user

        # Act
        result = await create_user_use_case.execute(username, email, password)

        # Assert
        assert result == expected_user
        mock_auth_service.hash_password.assert_called_once_with(password)
        mock_user_repository.get_by_email.assert_called_once_with(email)
        mock_user_repository.get_by_username.assert_called_once_with(username)
        mock_user_repository.create.assert_called_once()

    @pytest.mark.asyncio
    async def test_create_user_email_already_exists(
        self, create_user_use_case, mock_user_repository, mock_auth_service, fake
    ):
        """Test user creation when email already exists."""
        # Arrange
        username = fake.user_name()
        email = fake.email()
        password = "TestPassword123"

        existing_user = User(
            username="existing", email=email, password_hash="existing_hash"
        )
        mock_user_repository.get_by_email.return_value = existing_user

        # Act & Assert
        with pytest.raises(ValueError, match="User with this email already exists"):
            await create_user_use_case.execute(username, email, password)

        mock_user_repository.get_by_email.assert_called_once_with(email)
        mock_user_repository.get_by_username.assert_not_called()
        mock_user_repository.create.assert_not_called()

    @pytest.mark.asyncio
    async def test_create_user_username_already_exists(
        self, create_user_use_case, mock_user_repository, mock_auth_service, fake
    ):
        """Test user creation when username already exists."""
        # Arrange
        username = fake.user_name()
        email = fake.email()
        password = "TestPassword123"

        mock_user_repository.get_by_email.return_value = None
        existing_user = User(
            username=username,
            email="different@example.com",
            password_hash="existing_hash",
        )
        mock_user_repository.get_by_username.return_value = existing_user

        # Act & Assert
        with pytest.raises(ValueError, match="Username already taken"):
            await create_user_use_case.execute(username, email, password)

        mock_user_repository.get_by_email.assert_called_once_with(email)
        mock_user_repository.get_by_username.assert_called_once_with(username)
        mock_user_repository.create.assert_not_called()


class TestAuthenticateUserUseCase:
    """Test cases for AuthenticateUserUseCase."""

    @pytest.fixture
    def mock_user_repository(self):
        """Create a mock user repository."""
        return AsyncMock()

    @pytest.fixture
    def mock_auth_service(self):
        """Create a mock auth service."""
        return AsyncMock()

    @pytest.fixture
    def authenticate_user_use_case(self, mock_user_repository, mock_auth_service):
        """Create an AuthenticateUserUseCase instance with mocked dependencies."""
        return AuthenticateUserUseCase(mock_user_repository, mock_auth_service)

    @pytest.mark.asyncio
    async def test_authenticate_user_success(
        self, authenticate_user_use_case, mock_user_repository, mock_auth_service, fake
    ):
        """Test successful user authentication."""
        # Arrange
        email = fake.email()
        password = "TestPassword123"
        hashed_password = "hashed_password_123"

        user = User(
            username=fake.user_name(), email=email, password_hash=hashed_password
        )

        credentials = UserCredentials(email=email, password=password)

        mock_user_repository.get_by_email.return_value = user
        mock_auth_service.verify_password.return_value = True

        # Act
        result = await authenticate_user_use_case.execute(credentials)

        # Assert
        assert result == user
        mock_user_repository.get_by_email.assert_called_once_with(email)
        mock_auth_service.verify_password.assert_called_once_with(
            password, hashed_password
        )

    @pytest.mark.asyncio
    async def test_authenticate_user_not_found(
        self, authenticate_user_use_case, mock_user_repository, mock_auth_service, fake
    ):
        """Test user authentication when user not found."""
        # Arrange
        email = fake.email()
        password = "TestPassword123"
        credentials = UserCredentials(email=email, password=password)

        mock_user_repository.get_by_email.return_value = None

        # Act
        result = await authenticate_user_use_case.execute(credentials)

        # Assert
        assert result is None
        mock_user_repository.get_by_email.assert_called_once_with(email)
        mock_auth_service.verify_password.assert_not_called()

    @pytest.mark.asyncio
    async def test_authenticate_user_invalid_password(
        self, authenticate_user_use_case, mock_user_repository, mock_auth_service, fake
    ):
        """Test user authentication with invalid password."""
        # Arrange
        email = fake.email()
        password = "WrongPassword"
        hashed_password = "hashed_password_123"

        user = User(
            username=fake.user_name(), email=email, password_hash=hashed_password
        )

        credentials = UserCredentials(email=email, password=password)

        mock_user_repository.get_by_email.return_value = user
        mock_auth_service.verify_password.return_value = False

        # Act
        result = await authenticate_user_use_case.execute(credentials)

        # Assert
        assert result is None
        mock_user_repository.get_by_email.assert_called_once_with(email)
        mock_auth_service.verify_password.assert_called_once_with(
            password, hashed_password
        )


class TestGetUserUseCase:
    """Test cases for GetUserUseCase."""

    @pytest.fixture
    def mock_user_repository(self):
        """Create a mock user repository."""
        return AsyncMock()

    @pytest.fixture
    def get_user_use_case(self, mock_user_repository):
        """Create a GetUserUseCase instance with mocked dependencies."""
        return GetUserUseCase(mock_user_repository)

    @pytest.mark.asyncio
    async def test_get_user_success(
        self, get_user_use_case, mock_user_repository, fake
    ):
        """Test successful user retrieval."""
        # Arrange
        user_id = uuid4()
        user = User(
            username=fake.user_name(),
            email=fake.email(),
            password_hash="hashed_password_123",
        )

        mock_user_repository.get_by_id.return_value = user

        # Act
        result = await get_user_use_case.execute(user_id)

        # Assert
        assert result == user
        mock_user_repository.get_by_id.assert_called_once_with(user_id)

    @pytest.mark.asyncio
    async def test_get_user_not_found(self, get_user_use_case, mock_user_repository):
        """Test user retrieval when user not found."""
        # Arrange
        user_id = uuid4()
        mock_user_repository.get_by_id.return_value = None

        # Act
        result = await get_user_use_case.execute(user_id)

        # Assert
        assert result is None
        mock_user_repository.get_by_id.assert_called_once_with(user_id)


class TestListUsersUseCase:
    """Test cases for ListUsersUseCase."""

    @pytest.fixture
    def mock_user_repository(self):
        """Create a mock user repository."""
        return AsyncMock()

    @pytest.fixture
    def list_users_use_case(self, mock_user_repository):
        """Create a ListUsersUseCase instance with mocked dependencies."""
        return ListUsersUseCase(mock_user_repository)

    @pytest.mark.asyncio
    async def test_list_users_success(
        self, list_users_use_case, mock_user_repository, multiple_users
    ):
        """Test successful user listing."""
        # Arrange
        skip = 0
        limit = 10
        mock_user_repository.list_users.return_value = multiple_users

        # Act
        result = await list_users_use_case.execute(skip, limit)

        # Assert
        assert result == multiple_users
        mock_user_repository.list_users.assert_called_once_with(skip, limit)

    @pytest.mark.asyncio
    async def test_list_users_empty_result(
        self, list_users_use_case, mock_user_repository
    ):
        """Test user listing with empty result."""
        # Arrange
        skip = 0
        limit = 10
        mock_user_repository.list_users.return_value = []

        # Act
        result = await list_users_use_case.execute(skip, limit)

        # Assert
        assert result == []
        mock_user_repository.list_users.assert_called_once_with(skip, limit)

    @pytest.mark.asyncio
    async def test_list_users_with_pagination(
        self, list_users_use_case, mock_user_repository, multiple_users
    ):
        """Test user listing with pagination."""
        # Arrange
        skip = 5
        limit = 3
        mock_user_repository.list_users.return_value = multiple_users[:3]

        # Act
        result = await list_users_use_case.execute(skip, limit)

        # Assert
        assert result == multiple_users[:3]
        mock_user_repository.list_users.assert_called_once_with(skip, limit)
