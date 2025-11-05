from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from application.interfaces.auth_service import AuthService
from domain.entities.user import User

security = HTTPBearer()


class AuthGuard:
    """Authentication guard for protecting routes."""

    def __init__(self, auth_service: AuthService):
        self.auth_service = auth_service

    async def get_current_user(
        self, credentials: HTTPAuthorizationCredentials = Depends(security)
    ) -> User:
        """Get current authenticated user from token."""
        if not credentials:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Not authenticated",
                headers={"WWW-Authenticate": "Bearer"},
            )

        user = await self.auth_service.verify_token(credentials.credentials)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return user

    async def get_optional_user(
        self, credentials: HTTPAuthorizationCredentials | None = Depends(security)
    ) -> User | None:
        """Get current user if authenticated, None otherwise."""
        if not credentials:
            return None

        try:
            return await self.auth_service.verify_token(credentials.credentials)
        except:
            return None


def create_auth_guard(auth_service: AuthService) -> AuthGuard:
    """Factory function to create auth guard with dependency injection."""
    return AuthGuard(auth_service)
