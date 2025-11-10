# AI Writing Assistant - Setup Guide

## Quick Start (MVP Version)

This guide will help you get the AI Writing Assistant MVP running on your local machine.

### Prerequisites

- **Docker & Docker Compose** (recommended)
- **Python 3.11+** (if running without Docker)
- **PostgreSQL 15+** (if running without Docker)
- **Redis 7+** (if running without Docker)

### Option 1: Docker Compose (Recommended)

The easiest way to get started is using Docker Compose, which will set up all services automatically.

```bash
# 1. Navigate to project directory
cd clickboost-ai

# 2. Start all services
docker-compose up -d

# 3. Check if all services are running
docker-compose ps

# 4. View logs
docker-compose logs -f backend
```

**Access Points:**
- **API**: http://localhost:8765
- **API Docs**: http://localhost:8765/api/docs
- **PostgreSQL**: localhost:5432
- **Redis**: localhost:6379
- **RabbitMQ Management**: http://localhost:15672 (guest/guest)
- **MinIO Console**: http://localhost:9001 (minioadmin/minioadmin)

### Option 2: Manual Setup

#### 1. Set Up Database

```bash
# Start PostgreSQL
# Create database
createdb ai_writer

# Run schema
psql -d ai_writer -f DATABASE_SCHEMA.sql
```

#### 2. Set Up Redis

```bash
# Start Redis
redis-server
```

#### 3. Set Up Backend

```bash
# Navigate to backend
cd backend

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your settings

# Run the server
python app/main.py

# Or use uvicorn directly
uvicorn app.main:app --reload --port 8765
```

---

## Testing the MVP

### 1. Register a User

```bash
curl -X POST "http://localhost:8765/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePass123!",
    "license_key": "DEMO-LICENSE-KEY"
  }'
```

**Response:**
```json
{
  "access_token": "eyJhbGc...",
  "refresh_token": "eyJhbGc...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

Save the `access_token` for subsequent requests.

### 2. Configure an AI Provider

**OpenAI Example:**

```bash
curl -X POST "http://localhost:8765/api/v1/providers/configure" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "provider_type": "openai",
    "display_name": "My OpenAI Account",
    "api_key": "sk-proj-YOUR-OPENAI-API-KEY",
    "default_model": "gpt-4o-mini"
  }'
```

**Anthropic Example:**

```bash
curl -X POST "http://localhost:8765/api/v1/providers/configure" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "provider_type": "anthropic",
    "display_name": "My Anthropic Account",
    "api_key": "sk-ant-YOUR-ANTHROPIC-API-KEY",
    "default_model": "claude-3-5-sonnet-20241022"
  }'
```

**Response:**
```json
{
  "provider_id": "550e8400-e29b-41d4-a716-446655440000",
  "provider_type": "openai",
  "display_name": "My OpenAI Account",
  "default_model": "gpt-4o-mini",
  "enabled": true,
  "created_at": "2025-11-10T15:00:00Z",
  "last_validated": null
}
```

Save the `provider_id` for generating content.

### 3. Test Provider Connection

```bash
curl -X POST "http://localhost:8765/api/v1/providers/test?provider_id=YOUR_PROVIDER_ID" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Response:**
```json
{
  "status": "success",
  "response_time_ms": 234.5,
  "available_models_count": 4,
  "models": ["gpt-4o-mini", "gpt-4o", "gpt-4-turbo", "gpt-3.5-turbo"]
}
```

### 4. Generate an Article

```bash
curl -X POST "http://localhost:8765/api/v1/generate/single" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Benefits of Regular Exercise",
    "keywords": ["exercise", "health", "fitness", "wellness"],
    "word_count_min": 800,
    "word_count_max": 1200,
    "tone": "professional",
    "model_config": {
      "provider_id": "YOUR_PROVIDER_ID",
      "model": "gpt-4o-mini",
      "temperature": 0.7,
      "max_tokens": 4096
    },
    "seo_config": {
      "keyword_density": 0.02,
      "include_meta_description": true,
      "internal_links_count": 3,
      "external_links_count": 5
    },
    "include_faqs": true,
    "output_format": "html"
  }'
```

**Response:**
```json
{
  "article_id": "9f1a2b3c-4d5e-6f7g-8h9i-0j1k2l3m4n5o",
  "title": "The Complete Guide to Regular Exercise and Its Health Benefits",
  "content": "<article>...</article>",
  "word_count": 1047,
  "meta_description": "Discover the proven health benefits of regular exercise...",
  "focus_keyword": "exercise",
  "generation_stats": {
    "total_time_seconds": 12.5,
    "tokens_used": {
      "input": 234,
      "output": 1523,
      "total": 1757
    },
    "estimated_cost": 0.0003,
    "model": "gpt-4o-mini"
  },
  "created_at": "2025-11-10T15:30:00Z"
}
```

---

## API Documentation

Once the server is running, visit:

**http://localhost:8765/api/docs**

This provides an interactive Swagger UI where you can:
- View all available endpoints
- Test endpoints directly from the browser
- See request/response schemas
- Authenticate using the "Authorize" button

---

## What's Included in MVP

### ✅ Implemented Features

1. **User Authentication**
   - Register with email/password
   - Login and JWT token generation
   - Token refresh

2. **AI Provider Management**
   - Add/configure OpenAI provider
   - Add/configure Anthropic provider
   - Test provider connectivity
   - List configured providers
   - Delete providers

3. **Content Generation**
   - Single article generation
   - Customizable word count
   - Multiple tone options
   - SEO configuration
   - FAQ inclusion
   - Output format options (HTML, Markdown, Plain)

4. **Database**
   - PostgreSQL with complete schema
   - User management
   - Provider configuration
   - Article storage
   - Encrypted API key storage

5. **Security**
   - JWT authentication
   - Password hashing (bcrypt)
   - API key encryption (AES-256)
   - CORS configuration

### 🚧 Coming Next (Not Yet Implemented)

- Bulk article generation
- WordPress integration
- SERP scraping
- Content humanization
- Image generation
- Product roundups
- Local SEO pages
- Celery worker for background jobs
- Frontend (Electron app)

---

## Troubleshooting

### Database Connection Error

```
Error: could not connect to server
```

**Solution:** Make sure PostgreSQL is running and the DATABASE_URL in `.env` is correct.

```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# View logs
docker-compose logs postgres
```

### Import Errors

```
ModuleNotFoundError: No module named 'app'
```

**Solution:** Make sure you're running from the correct directory and virtual environment is activated.

```bash
# Should be in /backend directory
pwd

# Activate venv
source venv/bin/activate

# Run with full module path
python -m app.main
```

### API Key Encryption Error

```
cryptography.fernet.InvalidToken
```

**Solution:** Make sure SECRET_KEY in `.env` hasn't changed. If it has, you'll need to reconfigure all providers.

---

## Development Tips

### Restart Backend

```bash
# With Docker
docker-compose restart backend

# Without Docker
# Ctrl+C to stop, then:
uvicorn app.main:app --reload
```

### View Logs

```bash
# Docker logs
docker-compose logs -f backend

# Local logs
tail -f backend/logs/app.log
```

### Database Reset

```bash
# Drop and recreate database
docker-compose down -v
docker-compose up -d
```

### Test with Postman

Import the API collection:
1. Open Postman
2. Import > Link
3. Enter: http://localhost:8765/api/openapi.json

---

## Environment Variables

Key environment variables in `backend/.env`:

```bash
# Database
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/ai_writer

# Redis
REDIS_URL=redis://localhost:6379/0

# Security
SECRET_KEY=change-this-to-a-random-secret-key

# API
HOST=0.0.0.0
PORT=8765

# Logging
LOG_LEVEL=INFO
```

---

## Next Steps

1. **Test the MVP** - Try all the endpoints
2. **Add More Providers** - Configure Perplexity, Mistral, etc.
3. **Generate Content** - Create your first articles
4. **Review Code** - Explore the codebase
5. **Implement Bulk Features** - Start building Phase 2 features

---

## Support

For issues or questions:
- Check the API docs: http://localhost:8765/api/docs
- Review logs: `docker-compose logs -f`
- See ARCHITECTURE.md for design details
- See IMPLEMENTATION_ROADMAP.md for development plan

---

## Current MVP Status

**Version:** 0.1.0 (MVP)
**Status:** ✅ Basic functionality working
**Completion:** ~15% of full design specification

**What works:**
- User registration & login
- AI provider configuration (OpenAI, Anthropic)
- Single article generation
- API documentation

**What's next:**
- Bulk workflows
- WordPress integration
- Content humanization
- Frontend development

See IMPLEMENTATION_ROADMAP.md for the complete development plan.
