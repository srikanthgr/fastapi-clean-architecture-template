import hashlib
import secrets
from datetime import datetime, timedelta

from application.interfaces.auth_service import AuthService
from domain.entities.user import User
from domain.value_objects.auth import Token, UserCredentials


class JWTAuthService(AuthService):
    """JWT-based authentication service implementation."""

    def __init__(
        self,
        secret_key: str,
        algorithm: str = "HS256",
        access_token_expire_minutes: int = 30,
    ):
        self.secret_key = secret_key
        self.algorithm = algorithm
        self.access_token_expire_minutes = access_token_expire_minutes

    async def authenticate_user(self, credentials: UserCredentials) -> Token | None:
        """Authenticate user and return token if valid."""
        # This would typically check against a user repository
        # For now, this is a placeholder implementation

    async def hash_password(self, password: str) -> str:
        """Hash a password using bcrypt."""
        # In a real implementation, you would use bcrypt
        # For now, using a simple hash for demonstration
        salt = secrets.token_hex(16)
        password_hash = hashlib.pbkdf2_hmac(
            "sha256", password.encode(), salt.encode(), 100000
        )
        return f"{salt}:{password_hash.hex()}"

    async def verify_password(self, password: str, hashed_password: str) -> bool:
        """Verify a password against its hash."""
        try:
            salt, stored_hash = hashed_password.split(":")
            password_hash = hashlib.pbkdf2_hmac(
                "sha256", password.encode(), salt.encode(), 100000
            )
            return password_hash.hex() == stored_hash
        except ValueError:
            return False

    async def create_token(self, user: User) -> Token:
        """Create an authentication token for a user."""
        # In a real implementation, you would use PyJWT
        # For now, creating a simple token
        expires_at = datetime.utcnow() + timedelta(
            minutes=self.access_token_expire_minutes
        )
        {"sub": str(user.id), "email": user.email, "exp": expires_at.timestamp()}

        # This would be a real JWT token in production
        access_token = f"fake_jwt_token_{user.id}_{int(expires_at.timestamp())}"

        return Token(
            access_token=access_token, expires_in=self.access_token_expire_minutes * 60
        )

    async def verify_token(self, token: str) -> User | None:
        """Verify a token and return the associated user."""
        # In a real implementation, you would verify the JWT token
        # For now, this is a placeholder


class SimpleAuthService(AuthService):
    """Simple authentication service for development/testing."""

    def __init__(self):
        self.tokens: dict[str, User] = {}

    async def authenticate_user(self, credentials: UserCredentials) -> Token | None:
        """Authenticate user and return token if valid."""
        # This is a placeholder - in real implementation, check against user repository

    async def hash_password(self, password: str) -> str:
        """Hash a password."""
        import hashlib

        return hashlib.sha256(password.encode()).hexdigest()

    async def verify_password(self, password: str, hashed_password: str) -> bool:
        """Verify a password against its hash."""
        import hashlib

        return hashlib.sha256(password.encode()).hexdigest() == hashed_password

    async def create_token(self, user: User) -> Token:
        """Create an authentication token for a user."""
        token = f"simple_token_{user.id}_{secrets.token_hex(16)}"
        self.tokens[token] = user

        return Token(
            access_token=token,
            expires_in=3600,  # 1 hour
        )

    async def verify_token(self, token: str) -> User | None:
        """Verify a token and return the associated user."""
        return self.tokens.get(token)
