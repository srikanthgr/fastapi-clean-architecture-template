import os

from openai import OpenAI

from application.interfaces.ai_service import AIService
from domain.entities.user import Message


class OpenAIService(AIService):
    """OpenAI service implementation for AI/LLM operations."""

    def __init__(self, api_key: str | None = None):
        self.client = OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"))

    async def generate_response(
        self, messages: list[Message], model: str = "gpt-4o-mini"
    ) -> str:
        """Generate AI response based on conversation messages."""
        # Convert domain messages to OpenAI format
        openai_messages = [
            {
                "role": "system",
                "content": "You are a helpful assistant that can answer questions and help with tasks.",
            }
        ]

        for message in messages:
            openai_messages.append({"role": message.role, "content": message.content})

        response = self.client.chat.completions.create(
            model=model, messages=openai_messages 
        )

        return response.choices[0].message.content

    async def generate_text(self, prompt: str, model: str = "gpt-4o-mini") -> str:
        """Generate text based on a prompt."""
        response = self.client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful assistant that can answer questions and help with tasks.",
                },
                {"role": "user", "content": prompt},
            ],
        )

        return response.choices[0].message.content

    async def generate_image(self, prompt: str, model: str = "stable-diffusion") -> str:
        """Generate image based on a prompt."""
        # This would integrate with image generation services
        # For now, returning a placeholder
        return f"Generated image for prompt: {prompt}"

    async def generate_audio(self, prompt: str, model: str = "bark") -> str:
        """Generate audio based on a prompt."""
        # This would integrate with audio generation services
        # For now, returning a placeholder
        return f"Generated audio for prompt: {prompt}"

    async def generate_3d_geometry(self, prompt: str, model: str = "shap-e") -> str:
        """Generate 3D geometry based on a prompt."""
        # This would integrate with 3D generation services
        # For now, returning a placeholder
        return f"Generated 3D geometry for prompt: {prompt}"


class MockAIService(AIService):
    """Mock AI service for development/testing."""

    async def generate_response(
        self, messages: list[Message], model: str = "gpt-4o-mini"
    ) -> str:
        """Generate mock AI response."""
        return f"Mock AI response for {len(messages)} messages using {model}"

    async def generate_text(self, prompt: str, model: str = "gpt-4o-mini") -> str:
        """Generate mock text."""
        return f"Mock text response for: {prompt}"

    async def generate_image(self, prompt: str, model: str = "stable-diffusion") -> str:
        """Generate mock image."""
        return f"Mock image for: {prompt}"

    async def generate_audio(self, prompt: str, model: str = "bark") -> str:
        """Generate mock audio."""
        return f"Mock audio for: {prompt}"

    async def generate_3d_geometry(self, prompt: str, model: str = "shap-e") -> str:
        """Generate mock 3D geometry."""
        return f"Mock 3D geometry for: {prompt}"
