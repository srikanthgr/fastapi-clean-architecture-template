from abc import ABC, abstractmethod
from uuid import UUID

from domain.entities.user import Conversation, Message


class ConversationRepository(ABC):
    """Abstract repository interface for Conversation entity."""

    @abstractmethod
    async def create_conversation(self, conversation: Conversation) -> Conversation:
        """Create a new conversation."""

    @abstractmethod
    async def get_conversation_by_id(
        self, conversation_id: UUID
    ) -> Conversation | None:
        """Get conversation by ID."""

    @abstractmethod
    async def get_user_conversations(
        self, user_id: UUID, skip: int = 0, limit: int = 10
    ) -> list[Conversation]:
        """Get conversations for a user with pagination."""

    @abstractmethod
    async def update_conversation(self, conversation: Conversation) -> Conversation:
        """Update an existing conversation."""

    @abstractmethod
    async def delete_conversation(self, conversation_id: UUID) -> bool:
        """Delete a conversation by ID."""


class MessageRepository(ABC):
    """Abstract repository interface for Message entity."""

    @abstractmethod
    async def create_message(self, message: Message) -> Message:
        """Create a new message."""

    @abstractmethod
    async def get_messages_by_conversation(
        self, conversation_id: UUID, skip: int = 0, limit: int = 50
    ) -> list[Message]:
        """Get messages for a conversation with pagination."""

    @abstractmethod
    async def get_message_by_id(self, message_id: UUID) -> Message | None:
        """Get message by ID."""

    @abstractmethod
    async def update_message(self, message: Message) -> Message:
        """Update an existing message."""

    @abstractmethod
    async def delete_message(self, message_id: UUID) -> bool:
        """Delete a message by ID."""
