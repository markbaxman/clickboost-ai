"""
Article database models
"""
from sqlalchemy import Column, String, Text, Integer, DateTime, ForeignKey, ARRAY
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from app.core.database import Base


class Article(Base):
    """Article model"""

    __tablename__ = "articles"

    article_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False, index=True)
    job_id = Column(UUID(as_uuid=True), ForeignKey("bulk_jobs.job_id", ondelete="SET NULL"), nullable=True, index=True)

    # Content
    title = Column(Text)
    content = Column(Text)
    excerpt = Column(Text)
    format = Column(String(20), default="html")  # html, markdown, plain
    word_count = Column(Integer)
    status = Column(String(50), default="draft", index=True)  # draft, generated, published, failed

    # SEO metadata
    meta_title = Column(String(255))
    meta_description = Column(String(500))
    focus_keyword = Column(String(255), index=True)
    seo_score = Column(Integer)  # 0-100
    readability_score = Column(JSONB)

    # Generation metadata
    model_used = Column(String(100))
    tokens_used = Column(JSONB)  # {input: x, output: y}
    generation_time_seconds = Column(JSONB)
    estimated_cost = Column(JSONB)

    # Additional data
    keywords = Column(ARRAY(Text))
    categories = Column(ARRAY(Text))
    tags = Column(ARRAY(Text))
    custom_fields = Column(JSONB)

    # WordPress publishing
    wordpress_site_id = Column(UUID(as_uuid=True), ForeignKey("wordpress_sites.site_id", ondelete="SET NULL"), nullable=True)
    wordpress_post_id = Column(Integer, nullable=True)
    wordpress_url = Column(Text, nullable=True)
    published_at = Column(DateTime, nullable=True)
    scheduled_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<Article {self.title[:50] if self.title else self.article_id}>"


class BulkJob(Base):
    """Bulk job model"""

    __tablename__ = "bulk_jobs"

    job_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False, index=True)
    job_type = Column(String(50), nullable=False, index=True)  # bulk_articles, bulk_rewrite, etc.
    job_name = Column(String(255))
    configuration = Column(JSONB, nullable=False)
    total_items = Column(Integer, nullable=False)
    completed_items = Column(Integer, default=0)
    failed_items = Column(Integer, default=0)
    status = Column(String(50), default="queued", index=True)  # queued, processing, completed, failed, cancelled
    priority = Column(Integer, default=5)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    estimated_completion_time = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)
    costs_incurred = Column(JSONB, default={"api_cost": 0, "currency": "USD"})
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<BulkJob {self.job_name} ({self.status})>"


class WordPressSite(Base):
    """WordPress site connection model"""

    __tablename__ = "wordpress_sites"

    site_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False, index=True)
    site_name = Column(String(255))
    site_url = Column(String(500), nullable=False)
    auth_method = Column(String(50))  # application_password, jwt, oauth
    credentials_encrypted = Column(Text, nullable=False)
    default_settings = Column(JSONB)
    feature_support = Column(JSONB)
    wordpress_version = Column(String(20))
    status = Column(String(50), default="active", index=True)  # active, error, disconnected
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_connected = Column(DateTime, nullable=True)

    def __repr__(self):
        return f"<WordPressSite {self.site_name}>"
