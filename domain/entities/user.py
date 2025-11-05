from datetime import datetime
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class User(BaseModel):
    """User entity representing a user in the system."""

    id: UUID = Field(default_factory=uuid4)
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password_hash: str
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)

    def __eq__(self, other):
        """Equality based on ID."""
        if not isinstance(other, User):
            return False
        return self.id == other.id


class Conversation(BaseModel):
    """Conversation entity representing a chat conversation."""

    id: UUID = Field(default_factory=uuid4)
    user_id: UUID
    title: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime | None = None
    is_active: bool = True

    model_config = ConfigDict(from_attributes=True)

    def __eq__(self, other):
        """Equality based on ID."""
        if not isinstance(other, Conversation):
            return False
        return self.id == other.id


class Message(BaseModel):
    """Message entity representing a message in a conversation."""

    id: UUID = Field(default_factory=uuid4)
    conversation_id: UUID
    content: str = Field(..., min_length=1)
    role: str  # 'user' or 'assistant'
    created_at: datetime = Field(default_factory=datetime.utcnow)

    model_config = ConfigDict(from_attributes=True)

    def __eq__(self, other):
        """Equality based on ID."""
        if not isinstance(other, Message):
            return False
        return self.id == other.id
