from domain.entities.user import User
from domain.value_objects.auth import UserCredentials
from presentation.controllers.user_controller import UserResponse


class UserMapper:
    """Mapper for converting between domain entities and presentation models."""

    @staticmethod
    def to_response(user: User) -> UserResponse:
        """Convert User entity to UserResponse."""
        return UserResponse(
            id=user.id,
            username=user.username,
            email=user.email,
            is_active=user.is_active,
            created_at=user.created_at.isoformat(),
        )

    @staticmethod
    def to_responses(users: list[User]) -> list[UserResponse]:
        """Convert list of User entities to UserResponse list."""
        return [UserMapper.to_response(user) for user in users]

    @staticmethod
    def to_credentials(email: str, password: str) -> UserCredentials:
        """Convert email and password to UserCredentials."""
        return UserCredentials(email=email, password=password)

    @staticmethod
    def to_entity_data(username: str, email: str, password_hash: str) -> dict:
        """Convert user data to entity creation data."""
        return {"username": username, "email": email, "password_hash": password_hash}
