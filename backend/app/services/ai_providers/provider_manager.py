"""
AI Provider Manager Service
"""
from typing import Dict, Optional
from sqlalchemy.orm import Session
from uuid import UUID

from app.api.v1.models.provider import AIProvider as AIProviderModel
from app.services.ai_providers.base import AIProvider, TextResponse, ModelConfig
from app.services.ai_providers.openai_provider import OpenAIProvider
from app.services.ai_providers.anthropic_provider import AnthropicProvider
from app.core.security import encryption_service


class ProviderManager:
    """
    Manages AI provider instances and credentials
    """

    def __init__(self, db: Session):
        """
        Initialize provider manager

        Args:
            db: Database session
        """
        self.db = db
        self._provider_cache: Dict[str, AIProvider] = {}

    def _get_provider_class(self, provider_type: str):
        """
        Get provider class by type

        Args:
            provider_type: Type of provider

        Returns:
            Provider class

        Raises:
            ValueError: If provider type is not supported
        """
        providers = {
            "openai": OpenAIProvider,
            "anthropic": AnthropicProvider,
            # Add more providers here
            # "perplexity": PerplexityProvider,
            # "mistral": MistralProvider,
            # etc.
        }

        if provider_type not in providers:
            raise ValueError(f"Unsupported provider type: {provider_type}")

        return providers[provider_type]

    async def get_provider(self, provider_id: UUID) -> AIProvider:
        """
        Get provider instance by ID

        Args:
            provider_id: Provider UUID

        Returns:
            Provider instance

        Raises:
            ValueError: If provider not found or disabled
        """
        # Check cache first
        cache_key = str(provider_id)
        if cache_key in self._provider_cache:
            return self._provider_cache[cache_key]

        # Fetch from database
        provider_model = self.db.query(AIProviderModel).filter(
            AIProviderModel.provider_id == provider_id
        ).first()

        if not provider_model:
            raise ValueError(f"Provider not found: {provider_id}")

        if not provider_model.enabled:
            raise ValueError(f"Provider is disabled: {provider_id}")

        # Decrypt API key
        api_key = encryption_service.decrypt(provider_model.api_key_encrypted)

        # Get provider class
        provider_class = self._get_provider_class(provider_model.provider_type)

        # Initialize provider
        provider = provider_class(
            api_key=api_key,
            organization_id=provider_model.organization_id
        )

        # Cache provider instance
        self._provider_cache[cache_key] = provider

        return provider

    async def test_provider(self, provider_id: UUID) -> Dict:
        """
        Test provider connectivity and credentials

        Args:
            provider_id: Provider UUID

        Returns:
            Test result dictionary
        """
        import time

        try:
            provider = await self.get_provider(provider_id)

            # Test validation
            start_time = time.time()
            is_valid = await provider.validate_credentials()
            response_time = (time.time() - start_time) * 1000  # Convert to ms

            if not is_valid:
                return {
                    "status": "failed",
                    "error": "Invalid credentials"
                }

            # Get available models
            models = await provider.get_available_models()

            return {
                "status": "success",
                "response_time_ms": round(response_time, 2),
                "available_models_count": len(models),
                "models": [m.model_id for m in models]
            }

        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }

    async def generate_text(
        self,
        provider_id: UUID,
        prompt: str,
        config: ModelConfig
    ) -> TextResponse:
        """
        Generate text using specified provider

        Args:
            provider_id: Provider UUID
            prompt: Text prompt
            config: Model configuration

        Returns:
            Text response
        """
        provider = await self.get_provider(provider_id)
        return await provider.generate_text(prompt, config)

    def clear_cache(self, provider_id: Optional[UUID] = None):
        """
        Clear provider cache

        Args:
            provider_id: Optional provider ID to clear specific cache
        """
        if provider_id:
            cache_key = str(provider_id)
            if cache_key in self._provider_cache:
                del self._provider_cache[cache_key]
        else:
            self._provider_cache.clear()
