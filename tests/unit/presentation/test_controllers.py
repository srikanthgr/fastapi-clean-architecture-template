"""
Tests for presentation layer controllers.
"""

from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from fastapi import HTTPException

from domain.entities.user import User
from presentation.controllers.user_controller import UserController


class TestUserController:
    """Test cases for UserController."""

    @pytest.fixture
    def mock_use_cases(self):
        """Create mock use cases."""
        return {
            "create_user": AsyncMock(),
            "authenticate_user": AsyncMock(),
            "get_user": AsyncMock(),
            "list_users": AsyncMock(),
        }

    @pytest.fixture
    def mock_auth_guard(self):
        """Create mock auth guard."""
        return MagicMock()

    @pytest.fixture
    def user_controller(self, mock_use_cases, mock_auth_guard):
        """Create a UserController instance with mocked dependencies."""
        return UserController(
            create_user_use_case=mock_use_cases["create_user"],
            authenticate_user_use_case=mock_use_cases["authenticate_user"],
            get_user_use_case=mock_use_cases["get_user"],
            list_users_use_case=mock_use_cases["list_users"],
            auth_guard=mock_auth_guard,
        )

    @pytest.mark.asyncio
    async def test_create_user_success(self, user_controller, mock_use_cases, fake):
        """Test successful user creation through controller."""
        # Arrange
        username = fake.user_name()
        email = fake.email()
        password = "TestPassword123"

        expected_user = User(
            username=username, email=email, password_hash="hashed_password"
        )
        mock_use_cases["create_user"].return_value = expected_user

        # Act
        result = await user_controller.create_user(
            {"username": username, "email": email, "password": password}
        )

        # Assert
        assert result["username"] == username
        assert result["email"] == email
        assert result["is_active"] is True
        mock_use_cases["create_user"].assert_called_once_with(
            username=username, email=email, password=password
        )

    @pytest.mark.asyncio
    async def test_create_user_validation_error(
        self, user_controller, mock_use_cases, fake
    ):
        """Test user creation with validation error."""
        # Arrange
        username = fake.user_name()
        email = fake.email()
        password = "TestPassword123"

        mock_use_cases["create_user"].side_effect = ValueError(
            "User with this email already exists"
        )

        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await user_controller.create_user(
                {"username": username, "email": email, "password": password}
            )

        assert exc_info.value.status_code == 400
        assert "User with this email already exists" in str(exc_info.value.detail)

    @pytest.mark.asyncio
    async def test_login_success(self, user_controller, mock_use_cases, fake):
        """Test successful user login through controller."""
        # Arrange
        email = fake.email()
        password = "TestPassword123"

        user = User(
            username=fake.user_name(), email=email, password_hash="hashed_password"
        )
        mock_use_cases["authenticate_user"].return_value = user

        # Act
        result = await user_controller.login({"email": email, "password": password})

        # Assert
        assert result["access_token"] == "fake_token"
        assert result["token_type"] == "bearer"
        mock_use_cases["authenticate_user"].assert_called_once()

    @pytest.mark.asyncio
    async def test_login_invalid_credentials(
        self, user_controller, mock_use_cases, fake
    ):
        """Test login with invalid credentials."""
        # Arrange
        email = fake.email()
        password = "WrongPassword"

        mock_use_cases["authenticate_user"].return_value = None

        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await user_controller.login({"email": email, "password": password})

        assert exc_info.value.status_code == 401
        assert "Invalid credentials" in str(exc_info.value.detail)

    @pytest.mark.asyncio
    async def test_get_current_user_success(
        self, user_controller, mock_auth_guard, sample_user
    ):
        """Test getting current user through controller."""
        # Arrange
        mock_auth_guard.get_current_user.return_value = sample_user

        # Act
        result = await user_controller.get_current_user(sample_user)

        # Assert
        assert result["username"] == sample_user.username
        assert result["email"] == sample_user.email
        assert result["is_active"] == sample_user.is_active

    @pytest.mark.asyncio
    async def test_get_user_success(self, user_controller, mock_use_cases, sample_user):
        """Test getting user by ID through controller."""
        # Arrange
        user_id = sample_user.id
        mock_use_cases["get_user"].return_value = sample_user

        # Act
        result = await user_controller.get_user(user_id, sample_user)

        # Assert
        assert result["username"] == sample_user.username
        assert result["email"] == sample_user.email
        mock_use_cases["get_user"].assert_called_once_with(user_id)

    @pytest.mark.asyncio
    async def test_get_user_not_found(
        self, user_controller, mock_use_cases, sample_user
    ):
        """Test getting user by ID when not found."""
        # Arrange
        user_id = uuid4()
        mock_use_cases["get_user"].return_value = None

        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await user_controller.get_user(user_id, sample_user)

        assert exc_info.value.status_code == 404
        assert "User not found" in str(exc_info.value.detail)

    @pytest.mark.asyncio
    async def test_list_users_success(
        self, user_controller, mock_use_cases, multiple_users, sample_user
    ):
        """Test listing users through controller."""
        # Arrange
        skip = 0
        limit = 10
        mock_use_cases["list_users"].return_value = multiple_users

        # Act
        result = await user_controller.list_users(skip, limit, sample_user)

        # Assert
        assert len(result) == len(multiple_users)
        assert all("username" in user for user in result)
        assert all("email" in user for user in result)
        mock_use_cases["list_users"].assert_called_once_with(skip, limit)

    def test_controller_initialization(self, mock_use_cases, mock_auth_guard):
        """Test controller initialization."""
        # Act
        controller = UserController(
            create_user_use_case=mock_use_cases["create_user"],
            authenticate_user_use_case=mock_use_cases["authenticate_user"],
            get_user_use_case=mock_use_cases["get_user"],
            list_users_use_case=mock_use_cases["list_users"],
            auth_guard=mock_auth_guard,
        )

        # Assert
        assert controller.create_user_use_case == mock_use_cases["create_user"]
        assert (
            controller.authenticate_user_use_case == mock_use_cases["authenticate_user"]
        )
        assert controller.get_user_use_case == mock_use_cases["get_user"]
        assert controller.list_users_use_case == mock_use_cases["list_users"]
        assert controller.auth_guard == mock_auth_guard
        assert controller.router is not None

    def test_router_setup(self, user_controller):
        """Test that router is properly set up."""
        # Assert
        assert user_controller.router is not None
        assert user_controller.router.prefix == "/users"
        assert user_controller.router.tags == ["users"]

        # Check that routes are registered
        routes = [route.path for route in user_controller.router.routes]
        assert "/" in routes  # POST /users/
        assert "/login" in routes  # POST /users/login
        assert "/me" in routes  # GET /users/me
        assert "/{user_id}" in routes  # GET /users/{user_id}
        assert "/" in routes  # GET /users/ (list users)
