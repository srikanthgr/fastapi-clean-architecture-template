from abc import ABC, abstractmethod

from domain.entities.user import Message


class AIService(ABC):
    """Abstract interface for AI/LLM service."""

    @abstractmethod
    async def generate_response(
        self, messages: list[Message], model: str = "gpt-4o-mini"
    ) -> str:
        """Generate AI response based on conversation messages."""

    @abstractmethod
    async def generate_text(self, prompt: str, model: str = "gpt-4o-mini") -> str:
        """Generate text based on a prompt."""

    @abstractmethod
    async def generate_image(self, prompt: str, model: str = "stable-diffusion") -> str:
        """Generate image based on a prompt."""

    @abstractmethod
    async def generate_audio(self, prompt: str, model: str = "bark") -> str:
        """Generate audio based on a prompt."""

    @abstractmethod
    async def generate_3d_geometry(self, prompt: str, model: str = "shap-e") -> str:
        """Generate 3D geometry based on a prompt."""
