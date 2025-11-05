from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr

from application.use_cases.user_use_cases import (
    AuthenticateUserUseCase,
    CreateUserUseCase,
    GetUserUseCase,
    ListUsersUseCase,
)
from domain.entities.user import User
from domain.value_objects.auth import UserCredentials
from presentation.guards.auth_guard import AuthGuard


# Request/Response models
class UserCreateRequest(BaseModel):
    username: str
    email: EmailStr
    password: str


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: UUID
    username: str
    email: str
    is_active: bool
    created_at: str

    @classmethod
    def from_entity(cls, user: User) -> "UserResponse":
        return cls(
            id=user.id,
            username=user.username,
            email=user.email,
            is_active=user.is_active,
            created_at=user.created_at.isoformat(),
        )


class TokenResponse(BaseModel):
    access_token: str
    token_type: str


class UserController:
    """Controller for user-related operations."""

    def __init__(
        self,
        create_user_use_case: CreateUserUseCase,
        authenticate_user_use_case: AuthenticateUserUseCase,
        get_user_use_case: GetUserUseCase,
        list_users_use_case: ListUsersUseCase,
        auth_guard: AuthGuard,
    ):
        self.create_user_use_case = create_user_use_case
        self.authenticate_user_use_case = authenticate_user_use_case
        self.get_user_use_case = get_user_use_case
        self.list_users_use_case = list_users_use_case
        self.auth_guard = auth_guard
        self.router = APIRouter(prefix="/users", tags=["users"])
        self._setup_routes()

    def _setup_routes(self):
        """Setup API routes."""

        @self.router.post(
            "/", response_model=UserResponse, status_code=status.HTTP_201_CREATED
        )
        async def create_user(request: UserCreateRequest):
            """Create a new user."""
            try:
                user = await self.create_user_use_case.execute(
                    username=request.username,
                    email=request.email,
                    password=request.password,
                )
                return UserResponse.from_entity(user)
            except ValueError as e:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)
                )

        @self.router.post("/login", response_model=TokenResponse)
        async def login(request: UserLoginRequest):
            """Authenticate user and return token."""
            credentials = UserCredentials(
                email=request.email, password=request.password
            )
            user = await self.authenticate_user_use_case.execute(credentials)

            if not user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid credentials",
                )

            # In a real implementation, you would create a token here
            return TokenResponse(access_token="fake_token", token_type="bearer")

        @self.router.get("/me", response_model=UserResponse)
        async def get_current_user(
            current_user: User = Depends(self.auth_guard.get_current_user),
        ):
            """Get current authenticated user."""
            return UserResponse.from_entity(current_user)

        @self.router.get("/{user_id}", response_model=UserResponse)
        async def get_user(
            user_id: UUID,
            current_user: User = Depends(self.auth_guard.get_current_user),
        ):
            """Get user by ID."""
            user = await self.get_user_use_case.execute(user_id)
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
                )
            return UserResponse.from_entity(user)

        @self.router.get("/", response_model=list[UserResponse])
        async def list_users(
            skip: int = 0,
            limit: int = 10,
            current_user: User = Depends(self.auth_guard.get_current_user),
        ):
            """List users with pagination."""
            users = await self.list_users_use_case.execute(skip, limit)
            return [UserResponse.from_entity(user) for user in users]
