from typing import Any

from fastapi import HTTPException, status
from pydantic import BaseModel, ValidationError


class ValidationPipe:
    """Pipe for validating request data."""

    @staticmethod
    def validate_password(
        password: str, requirements: dict[str, Any] | None = None
    ) -> bool:
        """Validate password against requirements."""
        if not requirements:
            requirements = {
                "min_length": 8,
                "require_digit": True,
                "require_uppercase": True,
                "require_lowercase": True,
            }

        if len(password) < requirements.get("min_length", 8):
            raise ValueError("Password must be at least 8 characters long")

        if requirements.get("require_digit", True) and not any(
            char.isdigit() for char in password
        ):
            raise ValueError("Password must contain at least one digit")

        if requirements.get("require_uppercase", True) and not any(
            char.isupper() for char in password
        ):
            raise ValueError("Password must contain at least one uppercase letter")

        if requirements.get("require_lowercase", True) and not any(
            char.islower() for char in password
        ):
            raise ValueError("Password must contain at least one lowercase letter")

        return True

    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate email format."""
        import re

        pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        if not re.match(pattern, email):
            raise ValueError("Invalid email format")
        return True

    @staticmethod
    def validate_pagination(skip: int, limit: int) -> bool:
        """Validate pagination parameters."""
        if skip < 0:
            raise ValueError("Skip must be non-negative")
        if limit < 1 or limit > 100:
            raise ValueError("Limit must be between 1 and 100")
        return True

    @staticmethod
    def validate_model(model: str, allowed_models: list[str]) -> bool:
        """Validate AI model selection."""
        if model not in allowed_models:
            raise ValueError(f"Model must be one of: {', '.join(allowed_models)}")
        return True


class RequestValidationPipe:
    """Pipe for validating request models."""

    @staticmethod
    def validate_request(model_class: BaseModel, data: dict[str, Any]) -> BaseModel:
        """Validate request data against a Pydantic model."""
        try:
            return model_class(**data)
        except ValidationError as e:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Validation error: {e.errors()}",
            )
