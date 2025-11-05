"""
Tests for presentation layer guards.
"""

from unittest.mock import AsyncMock

import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from presentation.guards.auth_guard import AuthGuard


class TestAuthGuard:
    """Test cases for AuthGuard."""

    @pytest.fixture
    def mock_auth_service(self):
        """Create a mock auth service."""
        return AsyncMock()

    @pytest.fixture
    def auth_guard(self, mock_auth_service):
        """Create an AuthGuard instance with mocked dependencies."""
        return AuthGuard(mock_auth_service)

    @pytest.fixture
    def sample_credentials(self):
        """Create sample HTTP authorization credentials."""
        return HTTPAuthorizationCredentials(
            scheme="Bearer", credentials="test_token_123"
        )

    @pytest.mark.asyncio
    async def test_get_current_user_success(
        self, auth_guard, mock_auth_service, sample_credentials, sample_user
    ):
        """Test successful user authentication."""
        # Arrange
        mock_auth_service.verify_token.return_value = sample_user

        # Act
        result = await auth_guard.get_current_user(sample_credentials)

        # Assert
        assert result == sample_user
        mock_auth_service.verify_token.assert_called_once_with("test_token_123")

    @pytest.mark.asyncio
    async def test_get_current_user_invalid_token(
        self, auth_guard, mock_auth_service, sample_credentials
    ):
        """Test user authentication with invalid token."""
        # Arrange
        mock_auth_service.verify_token.return_value = None

        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await auth_guard.get_current_user(sample_credentials)

        assert exc_info.value.status_code == 401
        assert "Invalid authentication credentials" in str(exc_info.value.detail)
        assert exc_info.value.headers["WWW-Authenticate"] == "Bearer"

    @pytest.mark.asyncio
    async def test_get_current_user_no_credentials(self, auth_guard):
        """Test user authentication with no credentials."""
        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await auth_guard.get_current_user(None)

        assert exc_info.value.status_code == 401
        assert "Not authenticated" in str(exc_info.value.detail)
        assert exc_info.value.headers["WWW-Authenticate"] == "Bearer"

    @pytest.mark.asyncio
    async def test_get_optional_user_success(
        self, auth_guard, mock_auth_service, sample_credentials, sample_user
    ):
        """Test optional user authentication with valid token."""
        # Arrange
        mock_auth_service.verify_token.return_value = sample_user

        # Act
        result = await auth_guard.get_optional_user(sample_credentials)

        # Assert
        assert result == sample_user
        mock_auth_service.verify_token.assert_called_once_with("test_token_123")

    @pytest.mark.asyncio
    async def test_get_optional_user_invalid_token(
        self, auth_guard, mock_auth_service, sample_credentials
    ):
        """Test optional user authentication with invalid token."""
        # Arrange
        mock_auth_service.verify_token.return_value = None

        # Act
        result = await auth_guard.get_optional_user(sample_credentials)

        # Assert
        assert result is None
        mock_auth_service.verify_token.assert_called_once_with("test_token_123")

    @pytest.mark.asyncio
    async def test_get_optional_user_no_credentials(self, auth_guard):
        """Test optional user authentication with no credentials."""
        # Act
        result = await auth_guard.get_optional_user(None)

        # Assert
        assert result is None

    @pytest.mark.asyncio
    async def test_get_optional_user_exception(
        self, auth_guard, mock_auth_service, sample_credentials
    ):
        """Test optional user authentication when service raises exception."""
        # Arrange
        mock_auth_service.verify_token.side_effect = Exception("Service error")

        # Act
        result = await auth_guard.get_optional_user(sample_credentials)

        # Assert
        assert result is None
        mock_auth_service.verify_token.assert_called_once_with("test_token_123")

    def test_auth_guard_initialization(self, mock_auth_service):
        """Test AuthGuard initialization."""
        # Act
        guard = AuthGuard(mock_auth_service)

        # Assert
        assert guard.auth_service == mock_auth_service

    def test_create_auth_guard_factory(self, mock_auth_service):
        """Test create_auth_guard factory function."""
        # Import the factory function
        from presentation.guards.auth_guard import create_auth_guard

        # Act
        guard = create_auth_guard(mock_auth_service)

        # Assert
        assert isinstance(guard, AuthGuard)
        assert guard.auth_service == mock_auth_service


class TestAuthGuardIntegration:
    """Integration tests for AuthGuard."""

    @pytest.mark.asyncio
    async def test_guard_with_real_auth_service(self, sample_user):
        """Test guard with real auth service implementation."""
        # Arrange
        from infrastructure.external_services.auth_service_impl import (
            SimpleAuthService,
        )

        auth_service = SimpleAuthService()
        guard = AuthGuard(auth_service)

        # Create a token for the user
        token = await auth_service.create_token(sample_user)
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer", credentials=token.access_token
        )

        # Act
        result = await guard.get_current_user(credentials)

        # Assert
        assert result == sample_user

    @pytest.mark.asyncio
    async def test_guard_with_invalid_token(self):
        """Test guard with invalid token."""
        # Arrange
        from infrastructure.external_services.auth_service_impl import (
            SimpleAuthService,
        )

        auth_service = SimpleAuthService()
        guard = AuthGuard(auth_service)

        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer", credentials="invalid_token"
        )

        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await guard.get_current_user(credentials)

        assert exc_info.value.status_code == 401
        assert "Invalid authentication credentials" in str(exc_info.value.detail)

    @pytest.mark.asyncio
    async def test_optional_user_with_real_auth_service(self, sample_user):
        """Test optional user with real auth service."""
        # Arrange
        from infrastructure.external_services.auth_service_impl import (
            SimpleAuthService,
        )

        auth_service = SimpleAuthService()
        guard = AuthGuard(auth_service)

        # Create a token for the user
        token = await auth_service.create_token(sample_user)
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer", credentials=token.access_token
        )

        # Act
        result = await guard.get_optional_user(credentials)

        # Assert
        assert result == sample_user

    @pytest.mark.asyncio
    async def test_optional_user_with_invalid_token(self):
        """Test optional user with invalid token."""
        # Arrange
        from infrastructure.external_services.auth_service_impl import (
            SimpleAuthService,
        )

        auth_service = SimpleAuthService()
        guard = AuthGuard(auth_service)

        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer", credentials="invalid_token"
        )

        # Act
        result = await guard.get_optional_user(credentials)

        # Assert
        assert result is None
