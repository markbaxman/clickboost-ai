"""
Base AI provider interface
"""
from abc import ABC, abstractmethod
from typing import AsyncIterator, List, Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class ModelInfo:
    """Information about an AI model"""
    model_id: str
    display_name: str
    context_length: int
    max_output_tokens: int
    supports_streaming: bool
    supports_functions: bool
    supports_vision: bool
    cost_per_1k_input: Optional[float] = None
    cost_per_1k_output: Optional[float] = None


@dataclass
class TextResponse:
    """Response from text generation"""
    text: str
    tokens_used: Dict[str, int]
    model: str
    finish_reason: str
    cost: Optional[float] = None


@dataclass
class ModelConfig:
    """Configuration for model generation"""
    model: str
    temperature: float = 0.7
    max_tokens: int = 4096
    top_p: float = 1.0
    frequency_penalty: float = 0.0
    presence_penalty: float = 0.0
    stop_sequences: Optional[List[str]] = None


class AIProvider(ABC):
    """
    Abstract base class for AI providers

    All AI providers must implement this interface
    """

    def __init__(self, api_key: str, organization_id: Optional[str] = None):
        """
        Initialize the provider

        Args:
            api_key: API key for the provider
            organization_id: Optional organization ID
        """
        self.api_key = api_key
        self.organization_id = organization_id

    @abstractmethod
    async def generate_text(
        self,
        prompt: str,
        config: ModelConfig
    ) -> TextResponse:
        """
        Generate text from a prompt

        Args:
            prompt: Text prompt
            config: Model configuration

        Returns:
            Text response
        """
        pass

    @abstractmethod
    async def stream_text(
        self,
        prompt: str,
        config: ModelConfig
    ) -> AsyncIterator[str]:
        """
        Stream text generation from a prompt

        Args:
            prompt: Text prompt
            config: Model configuration

        Yields:
            Text chunks
        """
        pass

    @abstractmethod
    async def get_available_models(self) -> List[ModelInfo]:
        """
        Get list of available models

        Returns:
            List of model information
        """
        pass

    @abstractmethod
    async def validate_credentials(self) -> bool:
        """
        Validate API credentials

        Returns:
            True if valid, False otherwise
        """
        pass

    def calculate_cost(
        self,
        input_tokens: int,
        output_tokens: int,
        cost_per_1k_input: float,
        cost_per_1k_output: float
    ) -> float:
        """
        Calculate cost for token usage

        Args:
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens
            cost_per_1k_input: Cost per 1000 input tokens
            cost_per_1k_output: Cost per 1000 output tokens

        Returns:
            Total cost in USD
        """
        input_cost = (input_tokens / 1000) * cost_per_1k_input
        output_cost = (output_tokens / 1000) * cost_per_1k_output
        return round(input_cost + output_cost, 6)
