"""
Tests for domain value objects.
"""

import pytest
from pydantic import ValidationError

from domain.value_objects.auth import (
    PaginationParams,
    PasswordRequirements,
    Token,
    UserCredentials,
)


class TestToken:
    """Test cases for Token value object."""

    def test_token_creation_with_valid_data(self):
        """Test token creation with valid data."""
        token = Token(
            access_token="test_token_123", token_type="bearer", expires_in=3600
        )

        assert token.access_token == "test_token_123"
        assert token.token_type == "bearer"
        assert token.expires_in == 3600

    def test_token_creation_with_defaults(self):
        """Test token creation with default values."""
        token = Token(access_token="test_token_123")

        assert token.access_token == "test_token_123"
        assert token.token_type == "bearer"
        assert token.expires_in is None

    def test_token_validation_empty_access_token(self):
        """Test token validation with empty access token."""
        with pytest.raises(ValidationError) as exc_info:
            Token(access_token="")

        assert "at least 1 character" in str(exc_info.value)

    def test_token_validation_negative_expires_in(self):
        """Test token validation with negative expires_in."""
        with pytest.raises(ValidationError) as exc_info:
            Token(access_token="test_token", expires_in=-1)

        assert "greater than or equal to 0" in str(exc_info.value)


class TestUserCredentials:
    """Test cases for UserCredentials value object."""

    def test_credentials_creation_with_valid_data(self, fake):
        """Test credentials creation with valid data."""
        email = fake.email()
        password = "TestPassword123"

        credentials = UserCredentials(email=email, password=password)

        assert credentials.email == email
        assert credentials.password == password

    def test_credentials_validation_invalid_email(self):
        """Test credentials validation with invalid email."""
        with pytest.raises(ValidationError) as exc_info:
            UserCredentials(email="invalid-email", password="TestPassword123")

        assert "value is not a valid email address" in str(exc_info.value)

    def test_credentials_validation_empty_password(self):
        """Test credentials validation with empty password."""
        with pytest.raises(ValidationError) as exc_info:
            UserCredentials(email="test@example.com", password="")

        assert "at least 1 character" in str(exc_info.value)


class TestPasswordRequirements:
    """Test cases for PasswordRequirements value object."""

    def test_password_requirements_creation_with_defaults(self):
        """Test password requirements creation with default values."""
        requirements = PasswordRequirements()

        assert requirements.min_length == 8
        assert requirements.require_digit is True
        assert requirements.require_uppercase is True
        assert requirements.require_lowercase is True
        assert requirements.require_special_char is False

    def test_password_requirements_creation_with_custom_values(self):
        """Test password requirements creation with custom values."""
        requirements = PasswordRequirements(
            min_length=12,
            require_digit=False,
            require_uppercase=False,
            require_lowercase=True,
            require_special_char=True,
        )

        assert requirements.min_length == 12
        assert requirements.require_digit is False
        assert requirements.require_uppercase is False
        assert requirements.require_lowercase is True
        assert requirements.require_special_char is True

    def test_password_requirements_validation_negative_min_length(self):
        """Test password requirements validation with negative min_length."""
        with pytest.raises(ValidationError) as exc_info:
            PasswordRequirements(min_length=-1)

        assert "greater than or equal to 0" in str(exc_info.value)


class TestPaginationParams:
    """Test cases for PaginationParams value object."""

    def test_pagination_creation_with_defaults(self):
        """Test pagination creation with default values."""
        pagination = PaginationParams()

        assert pagination.skip == 0
        assert pagination.limit == 10
        assert pagination.offset == 0

    def test_pagination_creation_with_custom_values(self):
        """Test pagination creation with custom values."""
        pagination = PaginationParams(skip=20, limit=50)

        assert pagination.skip == 20
        assert pagination.limit == 50
        assert pagination.offset == 20

    def test_pagination_validation_negative_skip(self):
        """Test pagination validation with negative skip."""
        with pytest.raises(ValidationError) as exc_info:
            PaginationParams(skip=-1)

        assert "greater than or equal to 0" in str(exc_info.value)

    def test_pagination_validation_zero_limit(self):
        """Test pagination validation with zero limit."""
        with pytest.raises(ValidationError) as exc_info:
            PaginationParams(limit=0)

        assert "greater than or equal to 1" in str(exc_info.value)

    def test_pagination_validation_limit_too_high(self):
        """Test pagination validation with limit too high."""
        with pytest.raises(ValidationError) as exc_info:
            PaginationParams(limit=101)

        assert "less than or equal to 100" in str(exc_info.value)

    def test_pagination_offset_property(self):
        """Test pagination offset property."""
        pagination = PaginationParams(skip=15, limit=25)
        assert pagination.offset == 15
