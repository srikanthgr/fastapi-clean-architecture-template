"""
Main FastAPI application with Clean Architecture implementation.

This module sets up the FastAPI application with all layers:
- Domain (entities, value objects, repositories)
- Application (use cases, services)
- Infrastructure (external services, persistence)
- Presentation (controllers, routers, guards, middleware)
- Cross-cutting (mappers, pipes, exception filters)
"""

import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI

# Load environment variables
load_dotenv()

# Import infrastructure implementations

# Import application use cases
from application.use_cases.user_use_cases import (
    AuthenticateUserUseCase,
    CreateUserUseCase,
    GetUserUseCase,
    ListUsersUseCase,
)

# Import cross-cutting concerns
from cross_cutting.exception_filters.global_exception_handler import (
    GlobalExceptionHandler,
)
from infrastructure.external_services.ai_service_impl import (
    MockAIService,
    OpenAIService,
)
from infrastructure.external_services.auth_service_impl import SimpleAuthService
from infrastructure.repositories.user_repository_impl import InMemoryUserRepository

# Import presentation layer
from presentation.controllers.user_controller import UserController
from presentation.guards.auth_guard import create_auth_guard
from presentation.middleware.cors_middleware import add_cors_middleware
from presentation.middleware.logging_middleware import LoggingMiddleware


# Dependency injection container
class DIContainer:
    """Dependency injection container for managing dependencies."""

    def __init__(self):
        # Infrastructure layer
        self.user_repository = InMemoryUserRepository()
        self.auth_service = SimpleAuthService()
        self.ai_service = (
            OpenAIService() if os.getenv("OPENAI_API_KEY") else MockAIService()
        )

        # Application layer - User use cases
        self.create_user_use_case = CreateUserUseCase(
            user_repository=self.user_repository, auth_service=self.auth_service
        )
        self.authenticate_user_use_case = AuthenticateUserUseCase(
            user_repository=self.user_repository, auth_service=self.auth_service
        )
        self.get_user_use_case = GetUserUseCase(user_repository=self.user_repository)
        self.list_users_use_case = ListUsersUseCase(
            user_repository=self.user_repository
        )

        # Application layer - Conversation use cases
        # Note: In a real implementation, you would have conversation repositories
        # For now, we'll use mock implementations
        self.create_conversation_use_case = None  # Mock implementation
        self.get_conversation_use_case = None  # Mock implementation
        self.list_user_conversations_use_case = None  # Mock implementation
        self.create_message_use_case = None  # Mock implementation
        self.get_conversation_messages_use_case = None  # Mock implementation
        self.generate_ai_response_use_case = None  # Mock implementation

        # Presentation layer
        self.auth_guard = create_auth_guard(self.auth_service)

        # Controllers
        self.user_controller = UserController(
            create_user_use_case=self.create_user_use_case,
            authenticate_user_use_case=self.authenticate_user_use_case,
            get_user_use_case=self.get_user_use_case,
            list_users_use_case=self.list_users_use_case,
            auth_guard=self.auth_guard,
        )

        # Note: Conversation controller would be initialized here in a complete implementation
        self.conversation_controller = None


# Global DI container
container = DIContainer()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    print("🚀 Starting FastAPI application with Clean Architecture")
    yield
    # Shutdown
    print("🛑 Shutting down FastAPI application")


def create_app() -> FastAPI:
    """Create and configure FastAPI application."""

    app = FastAPI(
        title="FastAPI Clean Architecture",
        description="A FastAPI application implementing Clean Architecture principles",
        version="1.0.0",
        lifespan=lifespan,
    )

    # Add middleware
    add_cors_middleware(app)
    app.add_middleware(LoggingMiddleware)

    # Setup exception handlers
    GlobalExceptionHandler.setup_exception_handlers(app)

    # Include routers
    app.include_router(container.user_controller.router)

    # Add health check endpoint
    @app.get("/health")
    async def health_check():
        """Health check endpoint."""
        return {
            "status": "healthy",
            "architecture": "clean_architecture",
            "version": "1.0.0",
        }

    # Add root endpoint
    @app.get("/")
    async def root():
        """Root endpoint with API information."""
        return {
            "message": "FastAPI Clean Architecture API",
            "docs": "/docs",
            "health": "/health",
            "architecture": {
                "domain": "Entities, Value Objects, Repository Interfaces",
                "application": "Use Cases, Service Interfaces",
                "infrastructure": "External Services, Repository Implementations",
                "presentation": "Controllers, Routers, Guards, Middleware",
                "cross_cutting": "Mappers, Pipes, Exception Filters",
            },
        }

    return app


# Create the application
app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
