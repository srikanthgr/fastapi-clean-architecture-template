"""
Tests for AI service implementations in the infrastructure layer.
"""

from unittest.mock import MagicMock, patch

import pytest

from infrastructure.external_services.ai_service_impl import (
    MockAIService,
    OpenAIService,
)


class TestMockAIService:
    """Test cases for MockAIService."""

    @pytest.fixture
    def ai_service(self):
        """Create a MockAIService instance."""
        return MockAIService()

    @pytest.mark.asyncio
    async def test_generate_response(self, ai_service, multiple_messages):
        """Test generating AI response from messages."""
        # Act
        result = await ai_service.generate_response(multiple_messages, "gpt-4o-mini")

        # Assert
        assert isinstance(result, str)
        assert "Mock AI response" in result
        assert str(len(multiple_messages)) in result
        assert "gpt-4o-mini" in result

    @pytest.mark.asyncio
    async def test_generate_text(self, ai_service):
        """Test generating text from prompt."""
        # Arrange
        prompt = "Hello, how are you?"

        # Act
        result = await ai_service.generate_text(prompt, "gpt-4o-mini")

        # Assert
        assert isinstance(result, str)
        assert "Mock text response" in result
        assert prompt in result

    @pytest.mark.asyncio
    async def test_generate_image(self, ai_service):
        """Test generating image from prompt."""
        # Arrange
        prompt = "A beautiful sunset"

        # Act
        result = await ai_service.generate_image(prompt, "stable-diffusion")

        # Assert
        assert isinstance(result, str)
        assert "Mock image" in result
        assert prompt in result

    @pytest.mark.asyncio
    async def test_generate_audio(self, ai_service):
        """Test generating audio from prompt."""
        # Arrange
        prompt = "Hello world"

        # Act
        result = await ai_service.generate_audio(prompt, "bark")

        # Assert
        assert isinstance(result, str)
        assert "Mock audio" in result
        assert prompt in result

    @pytest.mark.asyncio
    async def test_generate_3d_geometry(self, ai_service):
        """Test generating 3D geometry from prompt."""
        # Arrange
        prompt = "A cube"

        # Act
        result = await ai_service.generate_3d_geometry(prompt, "shap-e")

        # Assert
        assert isinstance(result, str)
        assert "Mock 3D geometry" in result
        assert prompt in result

    @pytest.mark.asyncio
    async def test_different_models(self, ai_service):
        """Test that different models produce different responses."""
        # Arrange
        prompt = "Test prompt"

        # Act
        result1 = await ai_service.generate_text(prompt, "gpt-3.5-turbo")
        result2 = await ai_service.generate_text(prompt, "gpt-4")

        # Assert
        assert result1 != result2
        assert "gpt-3.5-turbo" in result1
        assert "gpt-4" in result2


class TestOpenAIService:
    """Test cases for OpenAIService."""

    @pytest.fixture
    def ai_service(self):
        """Create an OpenAIService instance."""
        return OpenAIService(api_key="test_api_key")

    @pytest.fixture
    def mock_openai_client(self):
        """Create a mock OpenAI client."""
        with patch(
            "clean_architecture.infrastructure.external_services.ai_service_impl.OpenAI"
        ) as mock:
            client = MagicMock()
            mock.return_value = client

            # Mock chat completion response
            mock_response = MagicMock()
            mock_response.choices = [MagicMock()]
            mock_response.choices[0].message.content = "Mocked AI response"
            client.chat.completions.create.return_value = mock_response

            yield client

    @pytest.mark.asyncio
    async def test_generate_response(
        self, ai_service, mock_openai_client, multiple_messages
    ):
        """Test generating AI response from messages."""
        # Act
        result = await ai_service.generate_response(multiple_messages, "gpt-4o-mini")

        # Assert
        assert result == "Mocked AI response"
        mock_openai_client.chat.completions.create.assert_called_once()

        # Check that the call was made with correct parameters
        call_args = mock_openai_client.chat.completions.create.call_args
        assert call_args[1]["model"] == "gpt-4o-mini"
        assert "messages" in call_args[1]

        # Check that system message is included
        messages = call_args[1]["messages"]
        assert messages[0]["role"] == "system"
        assert "helpful assistant" in messages[0]["content"]

    @pytest.mark.asyncio
    async def test_generate_text(self, ai_service, mock_openai_client):
        """Test generating text from prompt."""
        # Arrange
        prompt = "Hello, how are you?"

        # Act
        result = await ai_service.generate_text(prompt, "gpt-4o-mini")

        # Assert
        assert result == "Mocked AI response"
        mock_openai_client.chat.completions.create.assert_called_once()

        # Check that the call was made with correct parameters
        call_args = mock_openai_client.chat.completions.create.call_args
        assert call_args[1]["model"] == "gpt-4o-mini"
        assert "messages" in call_args[1]

        # Check that user message is included
        messages = call_args[1]["messages"]
        assert messages[1]["role"] == "user"
        assert messages[1]["content"] == prompt

    @pytest.mark.asyncio
    async def test_generate_image(self, ai_service):
        """Test generating image from prompt."""
        # Arrange
        prompt = "A beautiful sunset"

        # Act
        result = await ai_service.generate_image(prompt, "stable-diffusion")

        # Assert
        assert isinstance(result, str)
        assert "Generated image" in result
        assert prompt in result

    @pytest.mark.asyncio
    async def test_generate_audio(self, ai_service):
        """Test generating audio from prompt."""
        # Arrange
        prompt = "Hello world"

        # Act
        result = await ai_service.generate_audio(prompt, "bark")

        # Assert
        assert isinstance(result, str)
        assert "Generated audio" in result
        assert prompt in result

    @pytest.mark.asyncio
    async def test_generate_3d_geometry(self, ai_service):
        """Test generating 3D geometry from prompt."""
        # Arrange
        prompt = "A cube"

        # Act
        result = await ai_service.generate_3d_geometry(prompt, "shap-e")

        # Assert
        assert isinstance(result, str)
        assert "Generated 3D geometry" in result
        assert prompt in result

    @pytest.mark.asyncio
    async def test_different_models(self, ai_service, mock_openai_client):
        """Test that different models are passed correctly."""
        # Arrange
        prompt = "Test prompt"

        # Act
        await ai_service.generate_text(prompt, "gpt-3.5-turbo")
        await ai_service.generate_text(prompt, "gpt-4")

        # Assert
        assert mock_openai_client.chat.completions.create.call_count == 2

        # Check first call
        first_call = mock_openai_client.chat.completions.create.call_args_list[0]
        assert first_call[1]["model"] == "gpt-3.5-turbo"

        # Check second call
        second_call = mock_openai_client.chat.completions.create.call_args_list[1]
        assert second_call[1]["model"] == "gpt-4"

    @pytest.mark.asyncio
    async def test_message_conversion(
        self, ai_service, mock_openai_client, multiple_messages
    ):
        """Test that domain messages are converted to OpenAI format."""
        # Act
        await ai_service.generate_response(multiple_messages, "gpt-4o-mini")

        # Assert
        call_args = mock_openai_client.chat.completions.create.call_args
        messages = call_args[1]["messages"]

        # Check that system message is first
        assert messages[0]["role"] == "system"

        # Check that domain messages are converted
        for i, domain_message in enumerate(multiple_messages):
            openai_message = messages[i + 1]  # +1 because system message is first
            assert openai_message["role"] == domain_message.role
            assert openai_message["content"] == domain_message.content

    def test_openai_service_initialization_with_api_key(self):
        """Test OpenAIService initialization with API key."""
        # Act
        service = OpenAIService(api_key="test_key")

        # Assert
        assert service.client.api_key == "test_key"

    def test_openai_service_initialization_without_api_key(self):
        """Test OpenAIService initialization without API key."""
        # Act
        with patch.dict("os.environ", {"OPENAI_API_KEY": "env_key"}):
            service = OpenAIService()

        # Assert
        assert service.client.api_key == "env_key"


class TestAIServiceIntegration:
    """Integration tests for AI services."""

    @pytest.mark.asyncio
    async def test_service_consistency(self, multiple_messages):
        """Test that both services handle the same input consistently."""
        # Arrange
        mock_service = MockAIService()
        openai_service = OpenAIService(api_key="test_key")

        with patch(
            "clean_architecture.infrastructure.external_services.ai_service_impl.OpenAI"
        ) as mock:
            client = MagicMock()
            mock.return_value = client

            mock_response = MagicMock()
            mock_response.choices = [MagicMock()]
            mock_response.choices[0].message.content = "Consistent response"
            client.chat.completions.create.return_value = mock_response

            # Act
            mock_result = await mock_service.generate_response(
                multiple_messages, "gpt-4o-mini"
            )
            openai_result = await openai_service.generate_response(
                multiple_messages, "gpt-4o-mini"
            )

            # Assert
            assert isinstance(mock_result, str)
            assert isinstance(openai_result, str)
            assert len(mock_result) > 0
            assert len(openai_result) > 0

    @pytest.mark.asyncio
    async def test_error_handling(self, ai_service):
        """Test error handling in AI services."""
        # This test would be expanded to test actual error scenarios
        # when integrating with real OpenAI API
        assert True  # Placeholder for error handling tests
