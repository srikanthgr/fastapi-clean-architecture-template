from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from application.use_cases.conversation_use_cases import (
    CreateConversationUseCase,
    CreateMessageUseCase,
    GenerateAIResponseUseCase,
    GetConversationMessagesUseCase,
    GetConversationUseCase,
    ListUserConversationsUseCase,
)
from domain.entities.user import Conversation, Message
from domain.value_objects.auth import PaginationParams
from presentation.guards.auth_guard import AuthGuard


# Request/Response models
class ConversationCreateRequest(BaseModel):
    title: str


class MessageCreateRequest(BaseModel):
    content: str


class ConversationResponse(BaseModel):
    id: UUID
    user_id: UUID
    title: str
    created_at: str
    updated_at: str = None
    is_active: bool

    @classmethod
    def from_entity(cls, conversation: Conversation) -> "ConversationResponse":
        return cls(
            id=conversation.id,
            user_id=conversation.user_id,
            title=conversation.title,
            created_at=conversation.created_at.isoformat(),
            updated_at=conversation.updated_at.isoformat()
            if conversation.updated_at
            else None,
            is_active=conversation.is_active,
        )


class MessageResponse(BaseModel):
    id: UUID
    conversation_id: UUID
    content: str
    role: str
    created_at: str

    @classmethod
    def from_entity(cls, message: Message) -> "MessageResponse":
        return cls(
            id=message.id,
            conversation_id=message.conversation_id,
            content=message.content,
            role=message.role,
            created_at=message.created_at.isoformat(),
        )


class ConversationController:
    """Controller for conversation-related operations."""

    def __init__(
        self,
        create_conversation_use_case: CreateConversationUseCase,
        get_conversation_use_case: GetConversationUseCase,
        list_user_conversations_use_case: ListUserConversationsUseCase,
        create_message_use_case: CreateMessageUseCase,
        get_conversation_messages_use_case: GetConversationMessagesUseCase,
        generate_ai_response_use_case: GenerateAIResponseUseCase,
        auth_guard: AuthGuard,
    ):
        self.create_conversation_use_case = create_conversation_use_case
        self.get_conversation_use_case = get_conversation_use_case
        self.list_user_conversations_use_case = list_user_conversations_use_case
        self.create_message_use_case = create_message_use_case
        self.get_conversation_messages_use_case = get_conversation_messages_use_case
        self.generate_ai_response_use_case = generate_ai_response_use_case
        self.auth_guard = auth_guard
        self.router = APIRouter(prefix="/conversations", tags=["conversations"])
        self._setup_routes()

    def _setup_routes(self):
        """Setup API routes."""

        @self.router.post(
            "/",
            response_model=ConversationResponse,
            status_code=status.HTTP_201_CREATED,
        )
        async def create_conversation(
            request: ConversationCreateRequest,
            current_user: User = Depends(self.auth_guard.get_current_user),
        ):
            """Create a new conversation."""
            conversation = await self.create_conversation_use_case.execute(
                user_id=current_user.id, title=request.title
            )
            return ConversationResponse.from_entity(conversation)

        @self.router.get("/", response_model=list[ConversationResponse])
        async def list_conversations(
            skip: int = 0,
            limit: int = 10,
            current_user: User = Depends(self.auth_guard.get_current_user),
        ):
            """List user conversations with pagination."""
            pagination = PaginationParams(skip=skip, limit=limit)
            conversations = await self.list_user_conversations_use_case.execute(
                user_id=current_user.id, pagination=pagination
            )
            return [ConversationResponse.from_entity(conv) for conv in conversations]

        @self.router.get("/{conversation_id}", response_model=ConversationResponse)
        async def get_conversation(
            conversation_id: UUID,
            current_user: User = Depends(self.auth_guard.get_current_user),
        ):
            """Get conversation by ID."""
            conversation = await self.get_conversation_use_case.execute(conversation_id)
            if not conversation:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Conversation not found",
                )

            # Check if user owns this conversation
            if conversation.user_id != current_user.id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN, detail="Access denied"
                )

            return ConversationResponse.from_entity(conversation)

        @self.router.get(
            "/{conversation_id}/messages", response_model=list[MessageResponse]
        )
        async def get_messages(
            conversation_id: UUID,
            skip: int = 0,
            limit: int = 50,
            current_user: User = Depends(self.auth_guard.get_current_user),
        ):
            """Get messages in a conversation."""
            # Verify conversation ownership
            conversation = await self.get_conversation_use_case.execute(conversation_id)
            if not conversation or conversation.user_id != current_user.id:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Conversation not found",
                )

            pagination = PaginationParams(skip=skip, limit=limit)
            messages = await self.get_conversation_messages_use_case.execute(
                conversation_id, pagination
            )
            return [MessageResponse.from_entity(msg) for msg in messages]

        @self.router.post("/{conversation_id}/messages", response_model=MessageResponse)
        async def create_message(
            conversation_id: UUID,
            request: MessageCreateRequest,
            current_user: User = Depends(self.auth_guard.get_current_user),
        ):
            """Create a new message in a conversation."""
            # Verify conversation ownership
            conversation = await self.get_conversation_use_case.execute(conversation_id)
            if not conversation or conversation.user_id != current_user.id:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Conversation not found",
                )

            message = await self.create_message_use_case.execute(
                conversation_id=conversation_id, content=request.content, role="user"
            )
            return MessageResponse.from_entity(message)

        @self.router.post("/{conversation_id}/chat", response_model=MessageResponse)
        async def chat_with_ai(
            conversation_id: UUID,
            request: MessageCreateRequest,
            model: str = "gpt-4o-mini",
            current_user: User = Depends(self.auth_guard.get_current_user),
        ):
            """Send a message and get AI response."""
            # Verify conversation ownership
            conversation = await self.get_conversation_use_case.execute(conversation_id)
            if not conversation or conversation.user_id != current_user.id:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Conversation not found",
                )

            ai_message = await self.generate_ai_response_use_case.execute(
                conversation_id=conversation_id,
                user_message=request.content,
                model=model,
            )
            return MessageResponse.from_entity(ai_message)
