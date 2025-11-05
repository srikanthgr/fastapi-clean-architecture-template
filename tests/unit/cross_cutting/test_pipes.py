"""
Tests for cross-cutting pipes.
"""

import pytest
from fastapi import HTTPException
from pydantic import BaseModel

from cross_cutting.pipes.validation_pipe import (
    RequestValidationPipe,
    ValidationPipe,
)


class TestValidationPipe:
    """Test cases for ValidationPipe."""

    def test_validate_password_success(self):
        """Test successful password validation."""
        # Arrange
        password = "TestPassword123"
        requirements = {
            "min_length": 8,
            "require_digit": True,
            "require_uppercase": True,
            "require_lowercase": True,
        }

        # Act
        result = ValidationPipe.validate_password(password, requirements)

        # Assert
        assert result is True

    def test_validate_password_default_requirements(self):
        """Test password validation with default requirements."""
        # Arrange
        password = "TestPassword123"

        # Act
        result = ValidationPipe.validate_password(password)

        # Assert
        assert result is True

    def test_validate_password_too_short(self):
        """Test password validation with password too short."""
        # Arrange
        password = "Test1"  # Too short
        requirements = {"min_length": 8}

        # Act & Assert
        with pytest.raises(
            ValueError, match="Password must be at least 8 characters long"
        ):
            ValidationPipe.validate_password(password, requirements)

    def test_validate_password_no_digit(self):
        """Test password validation with no digit."""
        # Arrange
        password = "TestPassword"  # No digit
        requirements = {"require_digit": True}

        # Act & Assert
        with pytest.raises(
            ValueError, match="Password must contain at least one digit"
        ):
            ValidationPipe.validate_password(password, requirements)

    def test_validate_password_no_uppercase(self):
        """Test password validation with no uppercase letter."""
        # Arrange
        password = "testpassword123"  # No uppercase
        requirements = {"require_uppercase": True}

        # Act & Assert
        with pytest.raises(
            ValueError, match="Password must contain at least one uppercase letter"
        ):
            ValidationPipe.validate_password(password, requirements)

    def test_validate_password_no_lowercase(self):
        """Test password validation with no lowercase letter."""
        # Arrange
        password = "TESTPASSWORD123"  # No lowercase
        requirements = {"require_lowercase": True}

        # Act & Assert
        with pytest.raises(
            ValueError, match="Password must contain at least one lowercase letter"
        ):
            ValidationPipe.validate_password(password, requirements)

    def test_validate_password_multiple_requirements(self):
        """Test password validation with multiple requirements."""
        # Arrange
        password = "Test123"  # Missing uppercase
        requirements = {
            "min_length": 8,
            "require_digit": True,
            "require_uppercase": True,
            "require_lowercase": True,
        }

        # Act & Assert
        with pytest.raises(
            ValueError, match="Password must be at least 8 characters long"
        ):
            ValidationPipe.validate_password(password, requirements)

    def test_validate_email_success(self):
        """Test successful email validation."""
        # Arrange
        email = "test@example.com"

        # Act
        result = ValidationPipe.validate_email(email)

        # Assert
        assert result is True

    def test_validate_email_invalid(self):
        """Test email validation with invalid email."""
        # Arrange
        email = "invalid-email"

        # Act & Assert
        with pytest.raises(ValueError, match="Invalid email format"):
            ValidationPipe.validate_email(email)

    def test_validate_email_edge_cases(self):
        """Test email validation with edge cases."""
        # Valid emails
        valid_emails = [
            "test@example.com",
            "user.name@domain.co.uk",
            "user+tag@example.org",
            "123@456.com",
        ]

        for email in valid_emails:
            assert ValidationPipe.validate_email(email) is True

        # Invalid emails
        invalid_emails = [
            "invalid-email",
            "@example.com",
            "test@",
            "test.example.com",
            "",
        ]

        for email in invalid_emails:
            with pytest.raises(ValueError, match="Invalid email format"):
                ValidationPipe.validate_email(email)

    def test_validate_pagination_success(self):
        """Test successful pagination validation."""
        # Arrange
        skip = 0
        limit = 10

        # Act
        result = ValidationPipe.validate_pagination(skip, limit)

        # Assert
        assert result is True

    def test_validate_pagination_negative_skip(self):
        """Test pagination validation with negative skip."""
        # Arrange
        skip = -1
        limit = 10

        # Act & Assert
        with pytest.raises(ValueError, match="Skip must be non-negative"):
            ValidationPipe.validate_pagination(skip, limit)

    def test_validate_pagination_invalid_limit(self):
        """Test pagination validation with invalid limit."""
        # Arrange
        skip = 0
        limit = 0  # Invalid

        # Act & Assert
        with pytest.raises(ValueError, match="Limit must be between 1 and 100"):
            ValidationPipe.validate_pagination(skip, limit)

    def test_validate_pagination_limit_too_high(self):
        """Test pagination validation with limit too high."""
        # Arrange
        skip = 0
        limit = 101  # Too high

        # Act & Assert
        with pytest.raises(ValueError, match="Limit must be between 1 and 100"):
            ValidationPipe.validate_pagination(skip, limit)

    def test_validate_model_success(self):
        """Test successful model validation."""
        # Arrange
        model = "gpt-4o-mini"
        allowed_models = ["gpt-4o-mini", "gpt-4", "gpt-3.5-turbo"]

        # Act
        result = ValidationPipe.validate_model(model, allowed_models)

        # Assert
        assert result is True

    def test_validate_model_invalid(self):
        """Test model validation with invalid model."""
        # Arrange
        model = "invalid-model"
        allowed_models = ["gpt-4o-mini", "gpt-4", "gpt-3.5-turbo"]

        # Act & Assert
        with pytest.raises(ValueError, match="Model must be one of"):
            ValidationPipe.validate_model(model, allowed_models)


class TestRequestValidationPipe:
    """Test cases for RequestValidationPipe."""

    def test_validate_request_success(self):
        """Test successful request validation."""

        # Arrange
        class TestModel(BaseModel):
            name: str
            age: int

        data = {"name": "John", "age": 30}

        # Act
        result = RequestValidationPipe.validate_request(TestModel, data)

        # Assert
        assert isinstance(result, TestModel)
        assert result.name == "John"
        assert result.age == 30

    def test_validate_request_validation_error(self):
        """Test request validation with validation error."""

        # Arrange
        class TestModel(BaseModel):
            name: str
            age: int

        data = {"name": "John", "age": "invalid"}  # age should be int

        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            RequestValidationPipe.validate_request(TestModel, data)

        assert exc_info.value.status_code == 422
        assert "Validation error" in str(exc_info.value.detail)

    def test_validate_request_missing_fields(self):
        """Test request validation with missing required fields."""

        # Arrange
        class TestModel(BaseModel):
            name: str
            age: int

        data = {"name": "John"}  # Missing age

        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            RequestValidationPipe.validate_request(TestModel, data)

        assert exc_info.value.status_code == 422
        assert "Validation error" in str(exc_info.value.detail)

    def test_validate_request_extra_fields(self):
        """Test request validation with extra fields (should be ignored by default)."""

        # Arrange
        class TestModel(BaseModel):
            name: str
            age: int

        data = {"name": "John", "age": 30, "extra": "field"}

        # Act
        result = RequestValidationPipe.validate_request(TestModel, data)

        # Assert
        assert isinstance(result, TestModel)
        assert result.name == "John"
        assert result.age == 30
        # Extra field should be ignored

    def test_validate_request_with_optional_fields(self):
        """Test request validation with optional fields."""

        # Arrange
        class TestModel(BaseModel):
            name: str
            age: int = 25  # Default value
            email: str = None  # Optional

        data = {"name": "John"}

        # Act
        result = RequestValidationPipe.validate_request(TestModel, data)

        # Assert
        assert isinstance(result, TestModel)
        assert result.name == "John"
        assert result.age == 25
        assert result.email is None

    def test_validate_request_with_nested_models(self):
        """Test request validation with nested models."""

        # Arrange
        class Address(BaseModel):
            street: str
            city: str

        class Person(BaseModel):
            name: str
            address: Address

        data = {
            "name": "John",
            "address": {"street": "123 Main St", "city": "New York"},
        }

        # Act
        result = RequestValidationPipe.validate_request(Person, data)

        # Assert
        assert isinstance(result, Person)
        assert result.name == "John"
        assert isinstance(result.address, Address)
        assert result.address.street == "123 Main St"
        assert result.address.city == "New York"
