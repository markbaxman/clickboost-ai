"""
AI Provider database models
"""
from sqlalchemy import Column, String, Text, Boolean, DateTime, ForeignKey, Integer
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from app.core.database import Base


class AIProvider(Base):
    """AI Provider configuration model"""

    __tablename__ = "ai_providers"

    provider_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False, index=True)
    provider_type = Column(String(50), nullable=False)  # openai, anthropic, etc.
    display_name = Column(String(255))
    api_key_encrypted = Column(Text, nullable=False)
    api_endpoint = Column(String(500), nullable=True)
    organization_id = Column(String(255), nullable=True)
    rate_limits = Column(JSONB, default={"requests_per_minute": 60, "tokens_per_minute": 90000})
    default_model = Column(String(100))
    enabled = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_validated = Column(DateTime, nullable=True)

    def __repr__(self):
        return f"<AIProvider {self.display_name} ({self.provider_type})>"


class ModelRegistry(Base):
    """Global AI model registry"""

    __tablename__ = "models_registry"

    model_id = Column(String(255), primary_key=True)
    provider_type = Column(String(50), nullable=False, index=True)
    display_name = Column(String(255))
    context_length = Column(Integer, nullable=True)
    max_output_tokens = Column(Integer, nullable=True)
    supports_streaming = Column(Boolean, default=False)
    supports_functions = Column(Boolean, default=False)
    supports_vision = Column(Boolean, default=False)
    cost_per_1k_input = Column(JSONB, nullable=True)  # Decimal stored as string
    cost_per_1k_output = Column(JSONB, nullable=True)
    capabilities = Column(JSONB, default={})
    last_updated = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<ModelRegistry {self.model_id}>"
