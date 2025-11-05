"""
Tests for domain entities.
"""

from datetime import datetime
from uuid import UUID

import pytest
from pydantic import ValidationError

from domain.entities.user import Conversation, Message, User


class TestUser:
    """Test cases for User entity."""

    def test_user_creation_with_valid_data(self, fake):
        """Test user creation with valid data."""
        username = fake.user_name()
        email = fake.email()
        password_hash = "hashed_password_123"

        user = User(username=username, email=email, password_hash=password_hash)

        assert user.username == username
        assert user.email == email
        assert user.password_hash == password_hash
        assert user.is_active is True
        assert isinstance(user.id, UUID)
        assert isinstance(user.created_at, datetime)
        assert user.updated_at is None

    def test_user_creation_with_custom_values(self, fake):
        """Test user creation with custom values."""
        user_id = UUID("12345678-1234-5678-9012-123456789012")
        created_at = datetime(2023, 1, 1, 12, 0, 0)

        user = User(
            id=user_id,
            username="testuser",
            email="test@example.com",
            password_hash="hash123",
            is_active=False,
            created_at=created_at,
        )

        assert user.id == user_id
        assert user.is_active is False
        assert user.created_at == created_at

    def test_user_validation_username_too_short(self):
        """Test user validation with username too short."""
        with pytest.raises(ValidationError) as exc_info:
            User(
                username="ab",  # Too short
                email="test@example.com",
                password_hash="hash123",
            )

        assert "at least 3 characters" in str(exc_info.value)

    def test_user_validation_username_too_long(self):
        """Test user validation with username too long."""
        with pytest.raises(ValidationError) as exc_info:
            User(
                username="a" * 51,  # Too long
                email="test@example.com",
                password_hash="hash123",
            )

        assert "at most 50 characters" in str(exc_info.value)

    def test_user_validation_invalid_email(self):
        """Test user validation with invalid email."""
        with pytest.raises(ValidationError) as exc_info:
            User(
                username="testuser",
                email="invalid-email",  # Invalid email
                password_hash="hash123",
            )

        assert "value is not a valid email address" in str(exc_info.value)

    def test_user_equality(self, fake):
        """Test user equality based on ID."""
        user1 = User(
            username="testuser", email="test@example.com", password_hash="hash123"
        )

        user2 = User(
            id=user1.id,  # Same ID
            username="different",
            email="different@example.com",
            password_hash="different",
        )

        assert user1 == user2

    def test_user_inequality(self, fake):
        """Test user inequality with different IDs."""
        user1 = User(
            username="testuser", email="test@example.com", password_hash="hash123"
        )

        user2 = User(
            username="testuser", email="test@example.com", password_hash="hash123"
        )

        assert user1 != user2  # Different IDs


class TestConversation:
    """Test cases for Conversation entity."""

    def test_conversation_creation_with_valid_data(self, sample_user):
        """Test conversation creation with valid data."""
        conversation = Conversation(user_id=sample_user.id, title="Test Conversation")

        assert conversation.user_id == sample_user.id
        assert conversation.title == "Test Conversation"
        assert conversation.is_active is True
        assert isinstance(conversation.id, UUID)
        assert isinstance(conversation.created_at, datetime)
        assert conversation.updated_at is None

    def test_conversation_creation_with_custom_values(self, sample_user):
        """Test conversation creation with custom values."""
        conversation_id = UUID("12345678-1234-5678-9012-123456789012")
        created_at = datetime(2023, 1, 1, 12, 0, 0)

        conversation = Conversation(
            id=conversation_id,
            user_id=sample_user.id,
            title="Custom Conversation",
            created_at=created_at,
            is_active=False,
        )

        assert conversation.id == conversation_id
        assert conversation.created_at == created_at
        assert conversation.is_active is False

    def test_conversation_equality(self, sample_user):
        """Test conversation equality based on ID."""
        conv1 = Conversation(user_id=sample_user.id, title="Test Conversation")

        conv2 = Conversation(
            id=conv1.id,  # Same ID
            user_id=UUID("00000000-0000-0000-0000-000000000000"),  # Different user
            title="Different Title",
        )

        assert conv1 == conv2


class TestMessage:
    """Test cases for Message entity."""

    def test_message_creation_with_valid_data(self, sample_conversation):
        """Test message creation with valid data."""
        message = Message(
            conversation_id=sample_conversation.id,
            content="Hello, this is a test message",
            role="user",
        )

        assert message.conversation_id == sample_conversation.id
        assert message.content == "Hello, this is a test message"
        assert message.role == "user"
        assert isinstance(message.id, UUID)
        assert isinstance(message.created_at, datetime)

    def test_message_creation_with_custom_values(self, sample_conversation):
        """Test message creation with custom values."""
        message_id = UUID("12345678-1234-5678-9012-123456789012")
        created_at = datetime(2023, 1, 1, 12, 0, 0)

        message = Message(
            id=message_id,
            conversation_id=sample_conversation.id,
            content="Custom message",
            role="assistant",
            created_at=created_at,
        )

        assert message.id == message_id
        assert message.created_at == created_at
        assert message.role == "assistant"

    def test_message_validation_empty_content(self, sample_conversation):
        """Test message validation with empty content."""
        with pytest.raises(ValidationError) as exc_info:
            Message(
                conversation_id=sample_conversation.id,
                content="",  # Empty content
                role="user",
            )

        assert "at least 1 character" in str(exc_info.value)

    def test_message_equality(self, sample_conversation):
        """Test message equality based on ID."""
        msg1 = Message(
            conversation_id=sample_conversation.id, content="Test message", role="user"
        )

        msg2 = Message(
            id=msg1.id,  # Same ID
            conversation_id=UUID(
                "00000000-0000-0000-0000-000000000000"
            ),  # Different conversation
            content="Different content",
            role="assistant",
        )

        assert msg1 == msg2
