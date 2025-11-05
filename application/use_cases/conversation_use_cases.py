from uuid import UUID

from application.interfaces.ai_service import AIService
from domain.entities.user import Conversation, Message
from domain.repositories.conversation_repository import (
    ConversationRepository,
    MessageRepository,
)
from domain.value_objects.auth import PaginationParams


class CreateConversationUseCase:
    """Use case for creating a new conversation."""

    def __init__(self, conversation_repository: ConversationRepository):
        self.conversation_repository = conversation_repository

    async def execute(self, user_id: UUID, title: str) -> Conversation:
        """Create a new conversation for a user."""
        conversation = Conversation(user_id=user_id, title=title)
        return await self.conversation_repository.create_conversation(conversation)


class GetConversationUseCase:
    """Use case for getting a conversation by ID."""

    def __init__(self, conversation_repository: ConversationRepository):
        self.conversation_repository = conversation_repository

    async def execute(self, conversation_id: UUID) -> Conversation | None:
        """Get conversation by ID."""
        return await self.conversation_repository.get_conversation_by_id(
            conversation_id
        )


class ListUserConversationsUseCase:
    """Use case for listing user conversations with pagination."""

    def __init__(self, conversation_repository: ConversationRepository):
        self.conversation_repository = conversation_repository

    async def execute(
        self, user_id: UUID, pagination: PaginationParams
    ) -> list[Conversation]:
        """List conversations for a user with pagination."""
        return await self.conversation_repository.get_user_conversations(
            user_id, pagination.skip, pagination.limit
        )


class CreateMessageUseCase:
    """Use case for creating a new message."""

    def __init__(self, message_repository: MessageRepository):
        self.message_repository = message_repository

    async def execute(self, conversation_id: UUID, content: str, role: str) -> Message:
        """Create a new message in a conversation."""
        message = Message(conversation_id=conversation_id, content=content, role=role)
        return await self.message_repository.create_message(message)


class GetConversationMessagesUseCase:
    """Use case for getting messages in a conversation."""

    def __init__(self, message_repository: MessageRepository):
        self.message_repository = message_repository

    async def execute(
        self, conversation_id: UUID, pagination: PaginationParams
    ) -> list[Message]:
        """Get messages for a conversation with pagination."""
        return await self.message_repository.get_messages_by_conversation(
            conversation_id, pagination.skip, pagination.limit
        )


class GenerateAIResponseUseCase:
    """Use case for generating AI response in a conversation."""

    def __init__(self, message_repository: MessageRepository, ai_service: AIService):
        self.message_repository = message_repository
        self.ai_service = ai_service

    async def execute(
        self, conversation_id: UUID, user_message: str, model: str = "gpt-4o-mini"
    ) -> Message:
        """Generate AI response for a user message in a conversation."""
        # Create user message
        await self.message_repository.create_message(
            Message(conversation_id=conversation_id, content=user_message, role="user")
        )

        # Get conversation history
        messages = await self.message_repository.get_messages_by_conversation(
            conversation_id
        )

        # Generate AI response
        ai_response = await self.ai_service.generate_response(messages, model)

        # Create AI message
        ai_message = Message(
            conversation_id=conversation_id, content=ai_response, role="assistant"
        )

        return await self.message_repository.create_message(ai_message)
