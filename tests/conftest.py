"""
Pytest configuration and shared fixtures for testing the clean architecture.
"""

import asyncio
import os

# Add clean_architecture to path
import sys

import pytest
from faker import Faker

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "clean_architecture"))

from domain.entities.user import Conversation, Message, User
from domain.value_objects.auth import (
    PaginationParams,
    Token,
    UserCredentials,
)
from infrastructure.external_services.ai_service_impl import (
    MockAIService,
)
from infrastructure.external_services.auth_service_impl import (
    SimpleAuthService,
)
from infrastructure.repositories.user_repository_impl import (
    InMemoryUserRepository,
)


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def fake():
    """Faker instance for generating test data."""
    return Faker()


@pytest.fixture
def sample_user(fake):
    """Create a sample user for testing."""
    return User(
        username=fake.user_name(),
        email=fake.email(),
        password_hash="hashed_password_123",
    )


@pytest.fixture
def sample_conversation(sample_user):
    """Create a sample conversation for testing."""
    return Conversation(user_id=sample_user.id, title="Test Conversation")


@pytest.fixture
def sample_message(sample_conversation):
    """Create a sample message for testing."""
    return Message(
        conversation_id=sample_conversation.id,
        content="Hello, this is a test message",
        role="user",
    )


@pytest.fixture
def user_credentials(fake):
    """Create sample user credentials for testing."""
    return UserCredentials(email=fake.email(), password="TestPassword123")


@pytest.fixture
def pagination_params():
    """Create sample pagination parameters for testing."""
    return PaginationParams(skip=0, limit=10)


@pytest.fixture
def in_memory_user_repository():
    """Create an in-memory user repository for testing."""
    return InMemoryUserRepository()


@pytest.fixture
def auth_service():
    """Create an auth service for testing."""
    return SimpleAuthService()


@pytest.fixture
def ai_service():
    """Create an AI service for testing."""
    return MockAIService()


@pytest.fixture
def sample_token():
    """Create a sample token for testing."""
    return Token(access_token="test_token_123", token_type="bearer", expires_in=3600)


@pytest.fixture
def multiple_users(fake):
    """Create multiple users for testing."""
    users = []
    for _ in range(5):
        user = User(
            username=fake.user_name(),
            email=fake.email(),
            password_hash="hashed_password_123",
        )
        users.append(user)
    return users


@pytest.fixture
def multiple_conversations(sample_user, fake):
    """Create multiple conversations for testing."""
    conversations = []
    for i in range(3):
        conversation = Conversation(
            user_id=sample_user.id, title=f"Test Conversation {i + 1}"
        )
        conversations.append(conversation)
    return conversations


@pytest.fixture
def multiple_messages(sample_conversation, fake):
    """Create multiple messages for testing."""
    messages = []
    for i in range(5):
        message = Message(
            conversation_id=sample_conversation.id,
            content=f"Test message {i + 1}",
            role="user" if i % 2 == 0 else "assistant",
        )
        messages.append(message)
    return messages
