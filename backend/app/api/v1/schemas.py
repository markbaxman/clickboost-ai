"""
Pydantic schemas for API request/response validation
"""
from pydantic import BaseModel, EmailStr, UUID4, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


# ============================================================================
# Authentication Schemas
# ============================================================================

class UserRegister(BaseModel):
    """User registration request"""
    email: EmailStr
    password: str = Field(..., min_length=8)
    license_key: str


class UserLogin(BaseModel):
    """User login request"""
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Token response"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class RefreshTokenRequest(BaseModel):
    """Refresh token request"""
    refresh_token: str


# ============================================================================
# AI Provider Schemas
# ============================================================================

class ProviderType(str, Enum):
    """AI Provider types"""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    PERPLEXITY = "perplexity"
    MISTRAL = "mistral"
    OLLAMA = "ollama"
    OPENROUTER = "openrouter"
    GOOGLE = "google"
    COHERE = "cohere"


class ProviderCreate(BaseModel):
    """Create AI provider request"""
    provider_type: ProviderType
    display_name: str
    api_key: str
    organization_id: Optional[str] = None
    api_endpoint: Optional[str] = None
    rate_limits: Optional[Dict[str, int]] = None
    default_model: Optional[str] = None


class ProviderResponse(BaseModel):
    """AI provider response"""
    provider_id: UUID4
    provider_type: str
    display_name: str
    default_model: Optional[str]
    enabled: bool
    created_at: datetime
    last_validated: Optional[datetime]

    class Config:
        from_attributes = True


# ============================================================================
# Model Configuration Schemas
# ============================================================================

class ModelConfig(BaseModel):
    """AI model configuration"""
    provider_id: UUID4
    model: str
    temperature: float = Field(0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(4096, ge=1, le=128000)
    top_p: Optional[float] = Field(1.0, ge=0.0, le=1.0)
    frequency_penalty: Optional[float] = Field(0.0, ge=-2.0, le=2.0)
    presence_penalty: Optional[float] = Field(0.0, ge=-2.0, le=2.0)


# ============================================================================
# Article Generation Schemas
# ============================================================================

class ToneType(str, Enum):
    """Tone types"""
    PROFESSIONAL = "professional"
    CASUAL = "casual"
    AUTHORITATIVE = "authoritative"
    CONVERSATIONAL = "conversational"
    TECHNICAL = "technical"


class OutputFormat(str, Enum):
    """Output formats"""
    HTML = "html"
    MARKDOWN = "markdown"
    PLAIN = "plain"


class SEOConfig(BaseModel):
    """SEO optimization configuration"""
    keyword_density: float = Field(0.02, ge=0.0, le=0.1)
    include_meta_description: bool = True
    internal_links_count: int = Field(3, ge=0)
    external_links_count: int = Field(5, ge=0)


class ResearchConfig(BaseModel):
    """Content research configuration"""
    serp_scraping: bool = False
    fact_checking: bool = False
    citation_style: str = "inline"  # inline, footnote, endnote


class ArticleGenerationRequest(BaseModel):
    """Single article generation request"""
    topic: str
    keywords: List[str]
    outline_template_id: Optional[UUID4] = None
    word_count_min: int = Field(500, ge=100)
    word_count_max: int = Field(2000, ge=100)
    tone: ToneType = ToneType.PROFESSIONAL
    model_config: ModelConfig
    seo_config: Optional[SEOConfig] = None
    research_config: Optional[ResearchConfig] = None
    include_images: bool = False
    images_per_article: int = Field(0, ge=0, le=10)
    include_faqs: bool = False
    output_format: OutputFormat = OutputFormat.HTML


class ArticleResponse(BaseModel):
    """Article generation response"""
    article_id: UUID4
    title: str
    content: str
    word_count: int
    meta_description: Optional[str]
    focus_keyword: Optional[str]
    seo_score: Optional[int]
    readability_score: Optional[float]
    generation_stats: Dict[str, Any]
    created_at: datetime

    class Config:
        from_attributes = True


# ============================================================================
# Bulk Job Schemas
# ============================================================================

class JobType(str, Enum):
    """Job types"""
    BULK_ARTICLES = "bulk_articles"
    BULK_REWRITE = "bulk_rewrite"
    PRODUCT_ROUNDUP = "product_roundup"
    LOCAL_SEO = "local_seo"


class BulkArticleJobCreate(BaseModel):
    """Create bulk article job request"""
    job_name: str
    article_count: int = Field(..., ge=1, le=1000)
    keywords: List[Dict[str, Any]]
    tone: ToneType = ToneType.PROFESSIONAL
    word_count_min: int = Field(1500, ge=100)
    word_count_max: int = Field(2000, ge=100)
    model_config: ModelConfig
    seo_config: Optional[SEOConfig] = None
    research_config: Optional[ResearchConfig] = None
    include_images: bool = False
    images_per_article: int = Field(0, ge=0, le=10)
    include_faqs: bool = False
    output_format: OutputFormat = OutputFormat.HTML


class JobStatus(BaseModel):
    """Job status response"""
    job_id: UUID4
    job_name: str
    job_type: str
    status: str
    total_items: int
    completed_items: int
    failed_items: int
    progress_percentage: float
    current_task: Optional[str]
    started_at: Optional[datetime]
    estimated_completion_time: Optional[datetime]
    costs_incurred: Dict[str, Any]

    class Config:
        from_attributes = True


# ============================================================================
# WordPress Schemas
# ============================================================================

class WordPressSiteCreate(BaseModel):
    """Create WordPress site connection"""
    site_name: str
    site_url: str
    auth_method: str = "application_password"
    username: str
    password: str  # Application password or API key


class WordPressSiteResponse(BaseModel):
    """WordPress site response"""
    site_id: UUID4
    site_name: str
    site_url: str
    status: str
    wordpress_version: Optional[str]
    feature_support: Optional[Dict[str, bool]]
    created_at: datetime

    class Config:
        from_attributes = True
