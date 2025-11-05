"""
Tests for authentication service implementations in the infrastructure layer.
"""

import pytest

from domain.value_objects.auth import Token, UserCredentials
from infrastructure.external_services.auth_service_impl import (
    JWTAuthService,
    SimpleAuthService,
)


class TestSimpleAuthService:
    """Test cases for SimpleAuthService."""

    @pytest.fixture
    def auth_service(self):
        """Create a SimpleAuthService instance."""
        return SimpleAuthService()

    @pytest.mark.asyncio
    async def test_hash_password(self, auth_service):
        """Test password hashing."""
        # Arrange
        password = "TestPassword123"

        # Act
        hashed = await auth_service.hash_password(password)

        # Assert
        assert hashed != password
        assert len(hashed) > 0
        assert isinstance(hashed, str)

    @pytest.mark.asyncio
    async def test_verify_password_correct(self, auth_service):
        """Test password verification with correct password."""
        # Arrange
        password = "TestPassword123"
        hashed = await auth_service.hash_password(password)

        # Act
        result = await auth_service.verify_password(password, hashed)

        # Assert
        assert result is True

    @pytest.mark.asyncio
    async def test_verify_password_incorrect(self, auth_service):
        """Test password verification with incorrect password."""
        # Arrange
        password = "TestPassword123"
        wrong_password = "WrongPassword"
        hashed = await auth_service.hash_password(password)

        # Act
        result = await auth_service.verify_password(wrong_password, hashed)

        # Assert
        assert result is False

    @pytest.mark.asyncio
    async def test_verify_password_invalid_hash(self, auth_service):
        """Test password verification with invalid hash format."""
        # Arrange
        password = "TestPassword123"
        invalid_hash = "invalid_hash_format"

        # Act
        result = await auth_service.verify_password(password, invalid_hash)

        # Assert
        assert result is False

    @pytest.mark.asyncio
    async def test_create_token(self, auth_service, sample_user):
        """Test token creation."""
        # Act
        token = await auth_service.create_token(sample_user)

        # Assert
        assert isinstance(token, Token)
        assert token.access_token.startswith("simple_token_")
        assert token.token_type == "bearer"
        assert token.expires_in == 3600
        assert str(sample_user.id) in token.access_token

    @pytest.mark.asyncio
    async def test_verify_token_valid(self, auth_service, sample_user):
        """Test token verification with valid token."""
        # Arrange
        token = await auth_service.create_token(sample_user)

        # Act
        result = await auth_service.verify_token(token.access_token)

        # Assert
        assert result == sample_user

    @pytest.mark.asyncio
    async def test_verify_token_invalid(self, auth_service):
        """Test token verification with invalid token."""
        # Arrange
        invalid_token = "invalid_token"

        # Act
        result = await auth_service.verify_token(invalid_token)

        # Assert
        assert result is None

    @pytest.mark.asyncio
    async def test_authenticate_user_not_implemented(self, auth_service, fake):
        """Test authenticate_user method (not implemented in SimpleAuthService)."""
        # Arrange
        credentials = UserCredentials(email=fake.email(), password="TestPassword123")

        # Act
        result = await auth_service.authenticate_user(credentials)

        # Assert
        assert result is None


class TestJWTAuthService:
    """Test cases for JWTAuthService."""

    @pytest.fixture
    def auth_service(self):
        """Create a JWTAuthService instance."""
        return JWTAuthService(secret_key="test_secret_key")

    @pytest.mark.asyncio
    async def test_hash_password(self, auth_service):
        """Test password hashing with JWT service."""
        # Arrange
        password = "TestPassword123"

        # Act
        hashed = await auth_service.hash_password(password)

        # Assert
        assert hashed != password
        assert len(hashed) > 0
        assert isinstance(hashed, str)
        assert ":" in hashed  # Should contain salt:hash format

    @pytest.mark.asyncio
    async def test_verify_password_correct(self, auth_service):
        """Test password verification with correct password."""
        # Arrange
        password = "TestPassword123"
        hashed = await auth_service.hash_password(password)

        # Act
        result = await auth_service.verify_password(password, hashed)

        # Assert
        assert result is True

    @pytest.mark.asyncio
    async def test_verify_password_incorrect(self, auth_service):
        """Test password verification with incorrect password."""
        # Arrange
        password = "TestPassword123"
        wrong_password = "WrongPassword"
        hashed = await auth_service.hash_password(password)

        # Act
        result = await auth_service.verify_password(wrong_password, hashed)

        # Assert
        assert result is False

    @pytest.mark.asyncio
    async def test_create_token(self, auth_service, sample_user):
        """Test token creation with JWT service."""
        # Act
        token = await auth_service.create_token(sample_user)

        # Assert
        assert isinstance(token, Token)
        assert token.access_token.startswith("fake_jwt_token_")
        assert token.token_type == "bearer"
        assert token.expires_in == 1800  # 30 minutes * 60 seconds

    @pytest.mark.asyncio
    async def test_authenticate_user_not_implemented(self, auth_service, fake):
        """Test authenticate_user method (not implemented in JWTAuthService)."""
        # Arrange
        credentials = UserCredentials(email=fake.email(), password="TestPassword123")

        # Act
        result = await auth_service.authenticate_user(credentials)

        # Assert
        assert result is None

    @pytest.mark.asyncio
    async def test_verify_token_not_implemented(self, auth_service):
        """Test verify_token method (not implemented in JWTAuthService)."""
        # Arrange
        token = "some_token"

        # Act
        result = await auth_service.verify_token(token)

        # Assert
        assert result is None

    def test_jwt_service_initialization(self):
        """Test JWT service initialization with custom parameters."""
        # Act
        auth_service = JWTAuthService(
            secret_key="custom_secret",
            algorithm="HS512",
            access_token_expire_minutes=60,
        )

        # Assert
        assert auth_service.secret_key == "custom_secret"
        assert auth_service.algorithm == "HS512"
        assert auth_service.access_token_expire_minutes == 60

    def test_jwt_service_default_initialization(self):
        """Test JWT service initialization with default parameters."""
        # Act
        auth_service = JWTAuthService(secret_key="test_secret")

        # Assert
        assert auth_service.secret_key == "test_secret"
        assert auth_service.algorithm == "HS256"
        assert auth_service.access_token_expire_minutes == 30


class TestAuthServiceIntegration:
    """Integration tests for authentication services."""

    @pytest.mark.asyncio
    async def test_password_hashing_consistency(self):
        """Test that password hashing is consistent across services."""
        # Arrange
        simple_service = SimpleAuthService()
        jwt_service = JWTAuthService(secret_key="test_secret")
        password = "TestPassword123"

        # Act
        simple_hash = await simple_service.hash_password(password)
        jwt_hash = await jwt_service.hash_password(password)

        # Assert
        assert (
            simple_hash != jwt_hash
        )  # Different algorithms should produce different hashes
        assert len(simple_hash) > 0
        assert len(jwt_hash) > 0

    @pytest.mark.asyncio
    async def test_token_creation_differences(self, sample_user):
        """Test that different services create different token formats."""
        # Arrange
        simple_service = SimpleAuthService()
        jwt_service = JWTAuthService(secret_key="test_secret")

        # Act
        simple_token = await simple_service.create_token(sample_user)
        jwt_token = await jwt_service.create_token(sample_user)

        # Assert
        assert simple_token.access_token != jwt_token.access_token
        assert simple_token.token_type == jwt_token.token_type == "bearer"
        assert simple_token.expires_in != jwt_token.expires_in
