"""
Anthropic (Claude) provider implementation
"""
from typing import AsyncIterator, List, Optional
from anthropic import AsyncAnthropic, AnthropicError

from app.services.ai_providers.base import (
    AIProvider,
    TextResponse,
    ModelConfig,
    ModelInfo
)


class AnthropicProvider(AIProvider):
    """Anthropic (Claude) API provider"""

    # Model pricing (cost per 1k tokens)
    MODEL_PRICING = {
        "claude-3-5-sonnet-20241022": {"input": 0.003, "output": 0.015},
        "claude-3-opus-20240229": {"input": 0.015, "output": 0.075},
        "claude-3-sonnet-20240229": {"input": 0.003, "output": 0.015},
        "claude-3-haiku-20240307": {"input": 0.00025, "output": 0.00125},
    }

    def __init__(self, api_key: str, organization_id: Optional[str] = None):
        """
        Initialize Anthropic provider

        Args:
            api_key: Anthropic API key
            organization_id: Not used for Anthropic
        """
        super().__init__(api_key, organization_id)
        self.client = AsyncAnthropic(api_key=api_key)

    async def generate_text(
        self,
        prompt: str,
        config: ModelConfig
    ) -> TextResponse:
        """
        Generate text using Anthropic API

        Args:
            prompt: Text prompt
            config: Model configuration

        Returns:
            Text response
        """
        try:
            response = await self.client.messages.create(
                model=config.model,
                max_tokens=config.max_tokens,
                temperature=config.temperature,
                top_p=config.top_p,
                messages=[{"role": "user", "content": prompt}]
            )

            # Extract tokens
            input_tokens = response.usage.input_tokens
            output_tokens = response.usage.output_tokens

            # Calculate cost
            pricing = self.MODEL_PRICING.get(config.model, {"input": 0.003, "output": 0.015})
            cost = self.calculate_cost(
                input_tokens,
                output_tokens,
                pricing["input"],
                pricing["output"]
            )

            return TextResponse(
                text=response.content[0].text,
                tokens_used={
                    "input": input_tokens,
                    "output": output_tokens,
                    "total": input_tokens + output_tokens
                },
                model=response.model,
                finish_reason=response.stop_reason,
                cost=cost
            )

        except AnthropicError as e:
            raise Exception(f"Anthropic API error: {str(e)}")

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
            async with self.client.messages.stream(
                model=config.model,
                max_tokens=config.max_tokens,
                temperature=config.temperature,
                messages=[{"role": "user", "content": prompt}]
            ) as stream:
                async for text in stream.text_stream:
                    yield text

        except AnthropicError as e:
            raise Exception(f"Anthropic API error: {str(e)}")

    async def get_available_models(self) -> List[ModelInfo]:
        """
        Get list of available Anthropic models

        Returns:
            List of model information
        """
        models = [
            ModelInfo(
                model_id="claude-3-5-sonnet-20241022",
                display_name="Claude 3.5 Sonnet",
                context_length=200000,
                max_output_tokens=8192,
                supports_streaming=True,
                supports_functions=True,
                supports_vision=True,
                cost_per_1k_input=0.003,
                cost_per_1k_output=0.015
            ),
            ModelInfo(
                model_id="claude-3-opus-20240229",
                display_name="Claude 3 Opus",
                context_length=200000,
                max_output_tokens=4096,
                supports_streaming=True,
                supports_functions=True,
                supports_vision=True,
                cost_per_1k_input=0.015,
                cost_per_1k_output=0.075
            ),
            ModelInfo(
                model_id="claude-3-sonnet-20240229",
                display_name="Claude 3 Sonnet",
                context_length=200000,
                max_output_tokens=4096,
                supports_streaming=True,
                supports_functions=True,
                supports_vision=True,
                cost_per_1k_input=0.003,
                cost_per_1k_output=0.015
            ),
            ModelInfo(
                model_id="claude-3-haiku-20240307",
                display_name="Claude 3 Haiku",
                context_length=200000,
                max_output_tokens=4096,
                supports_streaming=True,
                supports_functions=False,
                supports_vision=True,
                cost_per_1k_input=0.00025,
                cost_per_1k_output=0.00125
            ),
        ]
        return models

    async def validate_credentials(self) -> bool:
        """
        Validate Anthropic API credentials

        Returns:
            True if valid, False otherwise
        """
        try:
            # Try a simple API call to validate
            await self.client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=10,
                messages=[{"role": "user", "content": "test"}]
            )
            return True
        except AnthropicError:
            return False
