from pydantic import BaseModel, Field


class Token(BaseModel):
    """Value object representing an authentication token."""

    access_token: str
    token_type: str = "bearer"
    expires_in: int


class UserCredentials(BaseModel):
    """Value object representing user login credentials."""

    email: str
    password: str


class PasswordRequirements(BaseModel):
    """Value object representing password validation requirements."""

    min_length: int = 8
    require_digit: bool = True
    require_uppercase: bool = True
    require_lowercase: bool = True
    require_special_char: bool = False


class PaginationParams(BaseModel):
    """Value object representing pagination parameters."""

    skip: int = Field(default=0, ge=0)
    limit: int = Field(default=10, ge=1, le=100)

    @property
    def offset(self) -> int:
        return self.skip
