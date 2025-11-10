-- AI Writing Assistant - PostgreSQL Database Schema
-- Version: 1.0.0
-- Description: Complete database schema for AI-powered writing assistant platform

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- ============================================================================
-- USERS & AUTHENTICATION
-- ============================================================================

CREATE TABLE users (
    user_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    license_type VARCHAR(50) NOT NULL CHECK (license_type IN ('monthly', 'yearly', 'lifetime', 'agency')),
    license_key VARCHAR(100) UNIQUE NOT NULL,
    license_expires_at TIMESTAMP,
    device_id VARCHAR(255),
    device_name VARCHAR(255),
    activation_count INTEGER DEFAULT 1,
    max_activations INTEGER DEFAULT 2,
    status VARCHAR(50) DEFAULT 'active' CHECK (status IN ('active', 'expired', 'suspended', 'cancelled')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_license_key ON users(license_key);
CREATE INDEX idx_users_status ON users(status);

-- Refresh tokens for JWT authentication
CREATE TABLE refresh_tokens (
    token_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    token_hash VARCHAR(255) NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    revoked_at TIMESTAMP
);

CREATE INDEX idx_refresh_tokens_user_id ON refresh_tokens(user_id);
CREATE INDEX idx_refresh_tokens_expires_at ON refresh_tokens(expires_at);

-- ============================================================================
-- AI PROVIDERS & MODELS
-- ============================================================================

CREATE TABLE ai_providers (
    provider_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    provider_type VARCHAR(50) NOT NULL CHECK (provider_type IN
        ('openai', 'anthropic', 'perplexity', 'mistral', 'ollama', 'openrouter', 'google', 'cohere')),
    display_name VARCHAR(255),
    api_key_encrypted TEXT NOT NULL, -- Encrypted with AES-256
    api_endpoint VARCHAR(500),
    organization_id VARCHAR(255),
    rate_limits JSONB DEFAULT '{"requests_per_minute": 60, "tokens_per_minute": 90000}'::jsonb,
    default_model VARCHAR(100),
    enabled BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_validated TIMESTAMP
);

CREATE INDEX idx_ai_providers_user_id ON ai_providers(user_id);
CREATE INDEX idx_ai_providers_type ON ai_providers(provider_type);
CREATE INDEX idx_ai_providers_enabled ON ai_providers(enabled);

-- Global model registry (updated automatically)
CREATE TABLE models_registry (
    model_id VARCHAR(255) PRIMARY KEY,
    provider_type VARCHAR(50) NOT NULL,
    display_name VARCHAR(255),
    context_length INTEGER,
    max_output_tokens INTEGER,
    supports_streaming BOOLEAN DEFAULT FALSE,
    supports_functions BOOLEAN DEFAULT FALSE,
    supports_vision BOOLEAN DEFAULT FALSE,
    cost_per_1k_input DECIMAL(10, 6),
    cost_per_1k_output DECIMAL(10, 6),
    capabilities JSONB,
    recommended_for TEXT[], -- Array of use cases
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_models_provider_type ON models_registry(provider_type);
CREATE INDEX idx_models_recommended_for ON models_registry USING GIN(recommended_for);

-- ============================================================================
-- OUTLINE TEMPLATES & STYLE PROFILES
-- ============================================================================

CREATE TABLE outline_templates (
    outline_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    outline_name VARCHAR(255) NOT NULL,
    category VARCHAR(100),
    prompt_layers JSONB NOT NULL,
    variables JSONB,
    usage_count INTEGER DEFAULT 0,
    is_public BOOLEAN DEFAULT FALSE, -- Allow sharing templates
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_outline_templates_user_id ON outline_templates(user_id);
CREATE INDEX idx_outline_templates_category ON outline_templates(category);
CREATE INDEX idx_outline_templates_public ON outline_templates(is_public);

CREATE TABLE style_profiles (
    style_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    style_name VARCHAR(255) NOT NULL,
    profile_data JSONB NOT NULL,
    sample_count INTEGER,
    total_words INTEGER,
    ai_prompt TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_style_profiles_user_id ON style_profiles(user_id);

-- ============================================================================
-- LINK PACKS
-- ============================================================================

CREATE TABLE link_packs (
    pack_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    pack_name VARCHAR(255) NOT NULL,
    pack_type VARCHAR(50) CHECK (pack_type IN ('internal', 'external', 'mixed')),
    links JSONB NOT NULL,
    rotation_strategy VARCHAR(50) DEFAULT 'random',
    max_links_per_article INTEGER DEFAULT 5,
    link_density_target DECIMAL(5, 3) DEFAULT 0.010, -- Links per 1000 words
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_link_packs_user_id ON link_packs(user_id);

-- ============================================================================
-- WORDPRESS SITES
-- ============================================================================

CREATE TABLE wordpress_sites (
    site_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    site_name VARCHAR(255),
    site_url VARCHAR(500) NOT NULL,
    auth_method VARCHAR(50) CHECK (auth_method IN ('application_password', 'jwt', 'oauth')),
    credentials_encrypted TEXT NOT NULL,
    default_settings JSONB,
    feature_support JSONB,
    wordpress_version VARCHAR(20),
    status VARCHAR(50) DEFAULT 'active' CHECK (status IN ('active', 'error', 'disconnected')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_connected TIMESTAMP
);

CREATE INDEX idx_wordpress_sites_user_id ON wordpress_sites(user_id);
CREATE INDEX idx_wordpress_sites_status ON wordpress_sites(status);

-- ============================================================================
-- BULK JOBS
-- ============================================================================

CREATE TABLE bulk_jobs (
    job_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    job_type VARCHAR(50) NOT NULL CHECK (job_type IN
        ('bulk_articles', 'bulk_rewrite', 'product_roundup', 'local_seo', 'outline_apply')),
    job_name VARCHAR(255),
    configuration JSONB NOT NULL,
    total_items INTEGER NOT NULL,
    completed_items INTEGER DEFAULT 0,
    failed_items INTEGER DEFAULT 0,
    status VARCHAR(50) DEFAULT 'queued' CHECK (status IN
        ('queued', 'processing', 'completed', 'failed', 'cancelled', 'paused')),
    priority INTEGER DEFAULT 5, -- 1-10, higher = more priority
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    estimated_completion_time TIMESTAMP,
    error_message TEXT,
    costs_incurred JSONB DEFAULT '{"api_cost": 0, "currency": "USD"}'::jsonb,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_bulk_jobs_user_id ON bulk_jobs(user_id);
CREATE INDEX idx_bulk_jobs_status ON bulk_jobs(status);
CREATE INDEX idx_bulk_jobs_type ON bulk_jobs(job_type);
CREATE INDEX idx_bulk_jobs_created_at ON bulk_jobs(created_at DESC);

-- Individual job tasks (for tracking progress)
CREATE TABLE job_tasks (
    task_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    job_id UUID NOT NULL REFERENCES bulk_jobs(job_id) ON DELETE CASCADE,
    task_index INTEGER NOT NULL,
    task_data JSONB NOT NULL,
    article_id UUID, -- Will reference articles table
    status VARCHAR(50) DEFAULT 'pending' CHECK (status IN
        ('pending', 'processing', 'completed', 'failed', 'skipped')),
    error_message TEXT,
    retry_count INTEGER DEFAULT 0,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_job_tasks_job_id ON job_tasks(job_id);
CREATE INDEX idx_job_tasks_status ON job_tasks(status);

-- ============================================================================
-- ARTICLES
-- ============================================================================

CREATE TABLE articles (
    article_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    job_id UUID REFERENCES bulk_jobs(job_id) ON DELETE SET NULL,
    title TEXT,
    content TEXT,
    excerpt TEXT,
    format VARCHAR(20) DEFAULT 'html' CHECK (format IN ('html', 'markdown', 'plain')),
    word_count INTEGER,
    status VARCHAR(50) DEFAULT 'draft' CHECK (status IN
        ('draft', 'generated', 'published', 'failed', 'deleted')),

    -- SEO metadata
    meta_title VARCHAR(255),
    meta_description VARCHAR(500),
    focus_keyword VARCHAR(255),
    seo_score INTEGER, -- 0-100
    readability_score DECIMAL(5, 2),

    -- Generation metadata
    model_used VARCHAR(100),
    tokens_used JSONB, -- {input: x, output: y}
    generation_time_seconds DECIMAL(10, 2),
    estimated_cost DECIMAL(10, 4),

    -- Additional data
    keywords TEXT[],
    categories TEXT[],
    tags TEXT[],
    custom_fields JSONB,

    -- WordPress publishing
    wordpress_site_id UUID REFERENCES wordpress_sites(site_id) ON DELETE SET NULL,
    wordpress_post_id INTEGER,
    wordpress_url TEXT,
    published_at TIMESTAMP,
    scheduled_at TIMESTAMP,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_articles_user_id ON articles(user_id);
CREATE INDEX idx_articles_job_id ON articles(job_id);
CREATE INDEX idx_articles_status ON articles(status);
CREATE INDEX idx_articles_created_at ON articles(created_at DESC);
CREATE INDEX idx_articles_focus_keyword ON articles(focus_keyword);
CREATE INDEX idx_articles_wordpress_site_id ON articles(wordpress_site_id);

-- Article citations
CREATE TABLE article_citations (
    citation_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    article_id UUID NOT NULL REFERENCES articles(article_id) ON DELETE CASCADE,
    claim TEXT NOT NULL,
    source_title TEXT,
    source_url TEXT,
    author VARCHAR(255),
    publication_date DATE,
    credibility_score DECIMAL(3, 2), -- 0-1
    citation_format JSONB, -- Different format styles
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_article_citations_article_id ON article_citations(article_id);

-- ============================================================================
-- IMAGES
-- ============================================================================

CREATE TABLE images (
    image_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    article_id UUID REFERENCES articles(article_id) ON DELETE SET NULL,
    job_id UUID REFERENCES bulk_jobs(job_id) ON DELETE SET NULL,

    -- Generation details
    provider VARCHAR(50),
    model VARCHAR(100),
    prompt TEXT,
    negative_prompt TEXT,

    -- File information
    file_path VARCHAR(500) NOT NULL,
    file_size INTEGER,
    width INTEGER,
    height INTEGER,
    format VARCHAR(20),

    -- Metadata
    alt_text TEXT,
    caption TEXT,

    -- WordPress
    wordpress_media_id INTEGER,
    wordpress_url TEXT,

    -- Generation stats
    generation_time_seconds DECIMAL(10, 2),
    estimated_cost DECIMAL(10, 4),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_images_user_id ON images(user_id);
CREATE INDEX idx_images_article_id ON images(article_id);
CREATE INDEX idx_images_job_id ON images(job_id);
CREATE INDEX idx_images_created_at ON images(created_at DESC);

-- ============================================================================
-- SERP CACHE
-- ============================================================================

CREATE TABLE serp_cache (
    cache_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    query_hash VARCHAR(64) UNIQUE NOT NULL, -- SHA256 of normalized query
    query_text TEXT NOT NULL,
    platform VARCHAR(50) NOT NULL CHECK (platform IN ('google', 'amazon', 'youtube')),
    location VARCHAR(100),
    language VARCHAR(10),
    results JSONB NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP NOT NULL,
    hit_count INTEGER DEFAULT 0
);

CREATE INDEX idx_serp_cache_query_hash ON serp_cache(query_hash);
CREATE INDEX idx_serp_cache_expires_at ON serp_cache(expires_at);
CREATE INDEX idx_serp_cache_platform ON serp_cache(platform);

-- ============================================================================
-- USAGE ANALYTICS (Non-Restrictive)
-- ============================================================================

CREATE TABLE usage_analytics (
    analytics_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    event_type VARCHAR(100) NOT NULL,
    event_data JSONB,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_usage_analytics_user_id ON usage_analytics(user_id);
CREATE INDEX idx_usage_analytics_event_type ON usage_analytics(event_type);
CREATE INDEX idx_usage_analytics_timestamp ON usage_analytics(timestamp DESC);

-- Aggregate daily statistics
CREATE TABLE daily_statistics (
    stat_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    date DATE NOT NULL,
    articles_generated INTEGER DEFAULT 0,
    words_generated INTEGER DEFAULT 0,
    images_generated INTEGER DEFAULT 0,
    api_cost_total DECIMAL(10, 4) DEFAULT 0,
    jobs_completed INTEGER DEFAULT 0,
    jobs_failed INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, date)
);

CREATE INDEX idx_daily_statistics_user_id ON daily_statistics(user_id);
CREATE INDEX idx_daily_statistics_date ON daily_statistics(date DESC);

-- ============================================================================
-- API RATE LIMITING
-- ============================================================================

CREATE TABLE rate_limit_buckets (
    bucket_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    bucket_type VARCHAR(50) NOT NULL, -- 'minute', 'hour', 'day'
    request_count INTEGER DEFAULT 0,
    window_start TIMESTAMP NOT NULL,
    window_end TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, bucket_type, window_start)
);

CREATE INDEX idx_rate_limit_user_id ON rate_limit_buckets(user_id);
CREATE INDEX idx_rate_limit_window_end ON rate_limit_buckets(window_end);

-- ============================================================================
-- SYSTEM CONFIGURATION
-- ============================================================================

CREATE TABLE system_config (
    config_key VARCHAR(255) PRIMARY KEY,
    config_value JSONB NOT NULL,
    description TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert default system configuration
INSERT INTO system_config (config_key, config_value, description) VALUES
('rate_limits_default', '{"monthly": {"requests_per_minute": 100, "jobs_per_hour": 10}, "yearly": {"requests_per_minute": 150, "jobs_per_hour": 20}, "lifetime": {"requests_per_minute": 200, "jobs_per_hour": 30}, "agency": {"requests_per_minute": 500, "jobs_per_hour": 100}}'::jsonb, 'Default rate limits by license tier'),
('ai_phrase_database', '{"hedging": ["it''s important to note that", "it''s worth mentioning"], "filler": ["in today''s world", "at the end of the day"]}'::jsonb, 'Common AI-generated phrases to detect'),
('feature_flags', '{"enable_serp_scraping": true, "enable_wordpress_publish": true, "enable_image_generation": true}'::jsonb, 'Feature toggles'),
('model_refresh_interval', '{"hours": 24}'::jsonb, 'How often to refresh model registry from providers');

-- ============================================================================
-- TRIGGERS
-- ============================================================================

-- Update updated_at timestamp automatically
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_ai_providers_updated_at BEFORE UPDATE ON ai_providers
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_outline_templates_updated_at BEFORE UPDATE ON outline_templates
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_style_profiles_updated_at BEFORE UPDATE ON style_profiles
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_link_packs_updated_at BEFORE UPDATE ON link_packs
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_wordpress_sites_updated_at BEFORE UPDATE ON wordpress_sites
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_bulk_jobs_updated_at BEFORE UPDATE ON bulk_jobs
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_articles_updated_at BEFORE UPDATE ON articles
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Update article count in outline templates
CREATE OR REPLACE FUNCTION increment_outline_usage()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE outline_templates
    SET usage_count = usage_count + 1
    WHERE outline_id = NEW.configuration->>'structure_template_id';
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER increment_outline_usage_trigger AFTER INSERT ON bulk_jobs
    FOR EACH ROW WHEN (NEW.job_type = 'bulk_articles')
    EXECUTE FUNCTION increment_outline_usage();

-- ============================================================================
-- VIEWS (FOR CONVENIENCE)
-- ============================================================================

-- View for job statistics
CREATE VIEW job_statistics AS
SELECT
    user_id,
    COUNT(*) as total_jobs,
    COUNT(*) FILTER (WHERE status = 'completed') as completed_jobs,
    COUNT(*) FILTER (WHERE status = 'failed') as failed_jobs,
    COUNT(*) FILTER (WHERE status = 'processing') as active_jobs,
    SUM(total_items) as total_items_processed,
    SUM((costs_incurred->>'api_cost')::decimal) as total_api_cost
FROM bulk_jobs
GROUP BY user_id;

-- View for user article statistics
CREATE VIEW user_article_stats AS
SELECT
    user_id,
    COUNT(*) as total_articles,
    SUM(word_count) as total_words,
    AVG(seo_score) as avg_seo_score,
    AVG(readability_score) as avg_readability,
    COUNT(*) FILTER (WHERE status = 'published') as published_count,
    SUM(estimated_cost) as total_generation_cost
FROM articles
GROUP BY user_id;

-- View for provider usage statistics
CREATE VIEW provider_usage_stats AS
SELECT
    a.user_id,
    a.model_used,
    COUNT(*) as usage_count,
    SUM((a.tokens_used->>'input')::integer) as total_input_tokens,
    SUM((a.tokens_used->>'output')::integer) as total_output_tokens,
    AVG(a.generation_time_seconds) as avg_generation_time,
    SUM(a.estimated_cost) as total_cost
FROM articles a
WHERE a.model_used IS NOT NULL
GROUP BY a.user_id, a.model_used;

-- ============================================================================
-- FUNCTIONS
-- ============================================================================

-- Function to clean expired SERP cache
CREATE OR REPLACE FUNCTION cleanup_expired_serp_cache()
RETURNS INTEGER AS $$
DECLARE
    deleted_count INTEGER;
BEGIN
    DELETE FROM serp_cache WHERE expires_at < CURRENT_TIMESTAMP;
    GET DIAGNOSTICS deleted_count = ROW_COUNT;
    RETURN deleted_count;
END;
$$ LANGUAGE plpgsql;

-- Function to calculate job progress percentage
CREATE OR REPLACE FUNCTION get_job_progress(job_uuid UUID)
RETURNS DECIMAL AS $$
DECLARE
    total INTEGER;
    completed INTEGER;
BEGIN
    SELECT total_items, completed_items INTO total, completed
    FROM bulk_jobs
    WHERE job_id = job_uuid;

    IF total = 0 THEN
        RETURN 0;
    END IF;

    RETURN ROUND((completed::DECIMAL / total::DECIMAL) * 100, 2);
END;
$$ LANGUAGE plpgsql;

-- Function to get user's remaining rate limit
CREATE OR REPLACE FUNCTION get_remaining_rate_limit(user_uuid UUID, bucket_type_param VARCHAR)
RETURNS INTEGER AS $$
DECLARE
    user_license VARCHAR;
    limit_config JSONB;
    current_count INTEGER;
    rate_limit INTEGER;
BEGIN
    -- Get user license type
    SELECT license_type INTO user_license FROM users WHERE user_id = user_uuid;

    -- Get rate limit configuration
    SELECT config_value->user_license->'requests_per_minute' INTO rate_limit
    FROM system_config WHERE config_key = 'rate_limits_default';

    -- Get current count in active window
    SELECT COALESCE(request_count, 0) INTO current_count
    FROM rate_limit_buckets
    WHERE user_id = user_uuid
    AND bucket_type = bucket_type_param
    AND window_end > CURRENT_TIMESTAMP
    ORDER BY window_start DESC
    LIMIT 1;

    RETURN rate_limit - current_count;
END;
$$ LANGUAGE plpgsql;

-- ============================================================================
-- SCHEDULED JOBS (Using pg_cron extension, optional)
-- ============================================================================

-- Clean expired SERP cache daily
-- SELECT cron.schedule('cleanup-serp-cache', '0 0 * * *', 'SELECT cleanup_expired_serp_cache()');

-- Clean old refresh tokens weekly
-- SELECT cron.schedule('cleanup-refresh-tokens', '0 0 * * 0', 'DELETE FROM refresh_tokens WHERE expires_at < CURRENT_TIMESTAMP');

-- ============================================================================
-- SAMPLE DATA (FOR DEVELOPMENT/TESTING)
-- ============================================================================

-- Insert sample AI phrase database
INSERT INTO system_config (config_key, config_value, description) VALUES
('ai_phrases_extended', '{
  "hedging": [
    "it''s important to note that",
    "it''s worth mentioning",
    "bear in mind",
    "keep in mind",
    "it should be noted"
  ],
  "filler": [
    "in today''s world",
    "in today''s digital age",
    "it goes without saying",
    "at the end of the day",
    "the fact of the matter is"
  ],
  "transitions": [
    "delve into",
    "dive deep into",
    "embark on a journey",
    "navigate the landscape",
    "unpack this concept"
  ],
  "emphatic": [
    "it''s crucial to understand",
    "it''s essential to recognize",
    "one must consider",
    "it cannot be overstated"
  ]
}'::jsonb, 'Extended AI phrase detection database');

-- ============================================================================
-- COMMENTS
-- ============================================================================

COMMENT ON TABLE users IS 'User accounts with license management';
COMMENT ON TABLE ai_providers IS 'User-configured AI API providers';
COMMENT ON TABLE models_registry IS 'Global registry of available AI models';
COMMENT ON TABLE outline_templates IS 'Reusable article structure templates';
COMMENT ON TABLE style_profiles IS 'Trained writing style profiles';
COMMENT ON TABLE link_packs IS 'Collections of links for article insertion';
COMMENT ON TABLE wordpress_sites IS 'Connected WordPress installations';
COMMENT ON TABLE bulk_jobs IS 'Batch content generation jobs';
COMMENT ON TABLE job_tasks IS 'Individual tasks within bulk jobs';
COMMENT ON TABLE articles IS 'Generated articles with metadata';
COMMENT ON TABLE article_citations IS 'Source citations for article claims';
COMMENT ON TABLE images IS 'AI-generated images';
COMMENT ON TABLE serp_cache IS 'Cached search engine results';
COMMENT ON TABLE usage_analytics IS 'User activity tracking (non-restrictive)';
COMMENT ON TABLE daily_statistics IS 'Aggregated daily usage metrics';
COMMENT ON TABLE rate_limit_buckets IS 'API rate limiting state';

-- ============================================================================
-- GRANTS (Adjust based on your user setup)
-- ============================================================================

-- Grant permissions to application user
-- GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO ai_writer_app;
-- GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO ai_writer_app;
-- GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO ai_writer_app;
