from app.services.ai.providers.base import AIProvider
from app.services.ai.providers.gemini_provider import GeminiProvider
from app.services.ai.providers.openai_provider import OpenAIProvider
from app.services.ai.providers.mock_ai_provider import MockAIProvider
from app.core.config import settings

def get_ai_provider(provider_name: str = None) -> AIProvider:
    provider = provider_name or settings.AI_PROVIDER
    if provider.lower() == "gemini" and settings.GEMINI_API_KEY:
        return GeminiProvider()
    elif provider.lower() == "openai" and settings.OPENAI_API_KEY:
        return OpenAIProvider()
    return MockAIProvider()

__all__ = ["AIProvider", "GeminiProvider", "OpenAIProvider", "MockAIProvider", "get_ai_provider"]
