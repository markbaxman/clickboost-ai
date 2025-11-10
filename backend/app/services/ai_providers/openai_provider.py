"""
OpenAI provider implementation
"""
from typing import AsyncIterator, List, Optional
from openai import AsyncOpenAI, OpenAIError
import asyncio

from app.services.ai_providers.base import (
    AIProvider,
    TextResponse,
    ModelConfig,
    ModelInfo
)


class OpenAIProvider(AIProvider):
    """OpenAI API provider"""

    # Model pricing (cost per 1k tokens)
    MODEL_PRICING = {
        "gpt-4-turbo-2024-04-09": {"input": 0.01, "output": 0.03},
        "gpt-4-turbo": {"input": 0.01, "output": 0.03},
        "gpt-4": {"input": 0.03, "output": 0.06},
        "gpt-4-32k": {"input": 0.06, "output": 0.12},
        "gpt-4o": {"input": 0.005, "output": 0.015},
        "gpt-4o-mini": {"input": 0.00015, "output": 0.0006},
        "gpt-3.5-turbo": {"input": 0.0005, "output": 0.0015},
        "gpt-3.5-turbo-16k": {"input": 0.003, "output": 0.004},
    }

    def __init__(self, api_key: str, organization_id: Optional[str] = None):
        """
        Initialize OpenAI provider

        Args:
            api_key: OpenAI API key
            organization_id: Optional organization ID
        """
        super().__init__(api_key, organization_id)
        self.client = AsyncOpenAI(
            api_key=api_key,
            organization=organization_id
        )

    async def generate_text(
        self,
        prompt: str,
        config: ModelConfig
    ) -> TextResponse:
        """
        Generate text using OpenAI API

        Args:
            prompt: Text prompt
            config: Model configuration

        Returns:
            Text response
        """
        try:
            response = await self.client.chat.completions.create(
                model=config.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=config.temperature,
                max_tokens=config.max_tokens,
                top_p=config.top_p,
                frequency_penalty=config.frequency_penalty,
                presence_penalty=config.presence_penalty,
                stop=config.stop_sequences
            )

            # Extract tokens
            input_tokens = response.usage.prompt_tokens
            output_tokens = response.usage.completion_tokens

            # Calculate cost
            pricing = self.MODEL_PRICING.get(config.model, {"input": 0.01, "output": 0.03})
            cost = self.calculate_cost(
                input_tokens,
                output_tokens,
                pricing["input"],
                pricing["output"]
            )

            return TextResponse(
                text=response.choices[0].message.content,
                tokens_used={
                    "input": input_tokens,
                    "output": output_tokens,
                    "total": input_tokens + output_tokens
                },
                model=response.model,
                finish_reason=response.choices[0].finish_reason,
                cost=cost
            )

        except OpenAIError as e:
            raise Exception(f"OpenAI API error: {str(e)}")

    async def stream_text(
        self,
        prompt: str,
        config: ModelConfig
    ) -> AsyncIterator[str]:
        """
        Stream text generation

        Args:
            prompt: Text prompt
            config: Model configuration

        Yields:
            Text chunks
        """
        try:
            stream = await self.client.chat.completions.create(
                model=config.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=config.temperature,
                max_tokens=config.max_tokens,
                top_p=config.top_p,
                stream=True
            )

            async for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content

        except OpenAIError as e:
            raise Exception(f"OpenAI API error: {str(e)}")

    async def get_available_models(self) -> List[ModelInfo]:
        """
        Get list of available OpenAI models

        Returns:
            List of model information
        """
        models = [
            ModelInfo(
                model_id="gpt-4-turbo-2024-04-09",
                display_name="GPT-4 Turbo",
                context_length=128000,
                max_output_tokens=4096,
                supports_streaming=True,
                supports_functions=True,
                supports_vision=True,
                cost_per_1k_input=0.01,
                cost_per_1k_output=0.03
            ),
            ModelInfo(
                model_id="gpt-4o",
                display_name="GPT-4o",
                context_length=128000,
                max_output_tokens=16384,
                supports_streaming=True,
                supports_functions=True,
                supports_vision=True,
                cost_per_1k_input=0.005,
                cost_per_1k_output=0.015
            ),
            ModelInfo(
                model_id="gpt-4o-mini",
                display_name="GPT-4o Mini",
                context_length=128000,
                max_output_tokens=16384,
                supports_streaming=True,
                supports_functions=True,
                supports_vision=True,
                cost_per_1k_input=0.00015,
                cost_per_1k_output=0.0006
            ),
            ModelInfo(
                model_id="gpt-3.5-turbo",
                display_name="GPT-3.5 Turbo",
                context_length=16385,
                max_output_tokens=4096,
                supports_streaming=True,
                supports_functions=True,
                supports_vision=False,
                cost_per_1k_input=0.0005,
                cost_per_1k_output=0.0015
            ),
        ]
        return models

    async def validate_credentials(self) -> bool:
        """
        Validate OpenAI API credentials

        Returns:
            True if valid, False otherwise
        """
        try:
            # Try a simple API call to validate
            await self.client.models.list()
            return True
        except OpenAIError:
            return False
