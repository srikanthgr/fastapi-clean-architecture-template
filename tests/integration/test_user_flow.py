"""
Integration tests for complete user flow.
"""

import pytest

from application.use_cases.user_use_cases import (
    AuthenticateUserUseCase,
    CreateUserUseCase,
    GetUserUseCase,
    ListUsersUseCase,
)
from domain.value_objects.auth import UserCredentials
from infrastructure.external_services.auth_service_impl import (
    SimpleAuthService,
)
from infrastructure.repositories.user_repository_impl import (
    InMemoryUserRepository,
)


class TestUserFlowIntegration:
    """Integration tests for complete user flow."""

    @pytest.fixture
    def user_repository(self):
        """Create a user repository for testing."""
        return InMemoryUserRepository()

    @pytest.fixture
    def auth_service(self):
        """Create an auth service for testing."""
        return SimpleAuthService()

    @pytest.fixture
    def use_cases(self, user_repository, auth_service):
        """Create use cases with real dependencies."""
        return {
            "create_user": CreateUserUseCase(user_repository, auth_service),
            "authenticate_user": AuthenticateUserUseCase(user_repository, auth_service),
            "get_user": GetUserUseCase(user_repository),
            "list_users": ListUsersUseCase(user_repository),
        }

    @pytest.mark.asyncio
    async def test_complete_user_lifecycle(self, use_cases, fake):
        """Test complete user lifecycle from creation to retrieval."""
        # Arrange
        username = fake.user_name()
        email = fake.email()
        password = "TestPassword123"

        # Act 1: Create user
        user = await use_cases["create_user"].execute(username, email, password)

        # Assert 1: User created successfully
        assert user.username == username
        assert user.email == email
        assert user.is_active is True
        assert user.password_hash != password  # Should be hashed

        # Act 2: Authenticate user
        credentials = UserCredentials(email=email, password=password)
        authenticated_user = await use_cases["authenticate_user"].execute(credentials)

        # Assert 2: User authenticated successfully
        assert authenticated_user == user

        # Act 3: Get user by ID
        retrieved_user = await use_cases["get_user"].execute(user.id)

        # Assert 3: User retrieved successfully
        assert retrieved_user == user

        # Act 4: List users
        users = await use_cases["list_users"].execute()

        # Assert 4: User appears in list
        assert len(users) == 1
        assert users[0] == user

    @pytest.mark.asyncio
    async def test_user_creation_duplicate_email(self, use_cases, fake):
        """Test user creation with duplicate email."""
        # Arrange
        username1 = fake.user_name()
        username2 = fake.user_name()
        email = fake.email()
        password = "TestPassword123"

        # Act 1: Create first user
        await use_cases["create_user"].execute(username1, email, password)

        # Act 2: Try to create second user with same email
        with pytest.raises(ValueError, match="User with this email already exists"):
            await use_cases["create_user"].execute(username2, email, password)

    @pytest.mark.asyncio
    async def test_user_creation_duplicate_username(self, use_cases, fake):
        """Test user creation with duplicate username."""
        # Arrange
        username = fake.user_name()
        email1 = fake.email()
        email2 = fake.email()
        password = "TestPassword123"

        # Act 1: Create first user
        await use_cases["create_user"].execute(username, email1, password)

        # Act 2: Try to create second user with same username
        with pytest.raises(ValueError, match="Username already taken"):
            await use_cases["create_user"].execute(username, email2, password)

    @pytest.mark.asyncio
    async def test_authentication_invalid_credentials(self, use_cases, fake):
        """Test authentication with invalid credentials."""
        # Arrange
        username = fake.user_name()
        email = fake.email()
        password = "TestPassword123"
        wrong_password = "WrongPassword"

        # Act 1: Create user
        await use_cases["create_user"].execute(username, email, password)

        # Act 2: Try to authenticate with wrong password
        credentials = UserCredentials(email=email, password=wrong_password)
        authenticated_user = await use_cases["authenticate_user"].execute(credentials)

        # Assert 2: Authentication failed
        assert authenticated_user is None

    @pytest.mark.asyncio
    async def test_authentication_nonexistent_user(self, use_cases, fake):
        """Test authentication with nonexistent user."""
        # Arrange
        email = fake.email()
        password = "TestPassword123"

        # Act: Try to authenticate nonexistent user
        credentials = UserCredentials(email=email, password=password)
        authenticated_user = await use_cases["authenticate_user"].execute(credentials)

        # Assert: Authentication failed
        assert authenticated_user is None

    @pytest.mark.asyncio
    async def test_multiple_users_management(self, use_cases, fake):
        """Test managing multiple users."""
        # Arrange
        users_data = [
            (fake.user_name(), fake.email(), "Password1"),
            (fake.user_name(), fake.email(), "Password2"),
            (fake.user_name(), fake.email(), "Password3"),
        ]

        # Act 1: Create multiple users
        created_users = []
        for username, email, password in users_data:
            user = await use_cases["create_user"].execute(username, email, password)
            created_users.append(user)

        # Assert 1: All users created
        assert len(created_users) == 3

        # Act 2: List all users
        all_users = await use_cases["list_users"].execute()

        # Assert 2: All users in list
        assert len(all_users) == 3
        for user in created_users:
            assert user in all_users

        # Act 3: Authenticate each user
        for i, (username, email, password) in enumerate(users_data):
            credentials = UserCredentials(email=email, password=password)
            authenticated_user = await use_cases["authenticate_user"].execute(
                credentials
            )

            # Assert 3: Each user authenticated successfully
            assert authenticated_user == created_users[i]

    @pytest.mark.asyncio
    async def test_user_pagination(self, use_cases, fake):
        """Test user listing with pagination."""
        # Arrange: Create 5 users
        users = []
        for i in range(5):
            user = await use_cases["create_user"].execute(
                fake.user_name(), fake.email(), f"Password{i}"
            )
            users.append(user)

        # Act 1: Get first page
        page1 = await use_cases["list_users"].execute(skip=0, limit=2)

        # Assert 1: First page has 2 users
        assert len(page1) == 2

        # Act 2: Get second page
        page2 = await use_cases["list_users"].execute(skip=2, limit=2)

        # Assert 2: Second page has 2 users
        assert len(page2) == 2

        # Act 3: Get third page
        page3 = await use_cases["list_users"].execute(skip=4, limit=2)

        # Assert 3: Third page has 1 user
        assert len(page3) == 1

        # Act 4: Get fourth page (should be empty)
        page4 = await use_cases["list_users"].execute(skip=6, limit=2)

        # Assert 4: Fourth page is empty
        assert len(page4) == 0

    @pytest.mark.asyncio
    async def test_password_security(self, use_cases, fake):
        """Test password security features."""
        # Arrange
        username = fake.user_name()
        email = fake.email()
        password = "TestPassword123"

        # Act 1: Create user
        user = await use_cases["create_user"].execute(username, email, password)

        # Assert 1: Password is hashed
        assert user.password_hash != password
        assert len(user.password_hash) > 0

        # Act 2: Verify password with correct password
        credentials_correct = UserCredentials(email=email, password=password)
        authenticated_user = await use_cases["authenticate_user"].execute(
            credentials_correct
        )

        # Assert 2: Correct password works
        assert authenticated_user == user

        # Act 3: Verify password with incorrect password
        credentials_wrong = UserCredentials(email=email, password="WrongPassword")
        wrong_auth_user = await use_cases["authenticate_user"].execute(
            credentials_wrong
        )

        # Assert 3: Wrong password fails
        assert wrong_auth_user is None

    @pytest.mark.asyncio
    async def test_user_uniqueness(self, use_cases, fake):
        """Test that user IDs are unique."""
        # Arrange
        users_data = [
            (fake.user_name(), fake.email(), "Password1"),
            (fake.user_name(), fake.email(), "Password2"),
            (fake.user_name(), fake.email(), "Password3"),
        ]

        # Act: Create multiple users
        created_users = []
        for username, email, password in users_data:
            user = await use_cases["create_user"].execute(username, email, password)
            created_users.append(user)

        # Assert: All user IDs are unique
        user_ids = [user.id for user in created_users]
        assert len(user_ids) == len(set(user_ids))

        # Assert: All usernames are unique
        usernames = [user.username for user in created_users]
        assert len(usernames) == len(set(usernames))

        # Assert: All emails are unique
        emails = [user.email for user in created_users]
        assert len(emails) == len(set(emails))
