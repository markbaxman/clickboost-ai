# API Specifications - AI Writing Assistant

## Table of Contents
1. [Authentication](#authentication)
2. [AI Providers](#ai-providers)
3. [Content Generation](#content-generation)
4. [Bulk Workflows](#bulk-workflows)
5. [SEO & Research](#seo--research)
6. [WordPress Integration](#wordpress-integration)
7. [Content Refinement](#content-refinement)
8. [Image Generation](#image-generation)
9. [Error Handling](#error-handling)
10. [Rate Limiting](#rate-limiting)

---

## Base URL

```
Local Development: http://localhost:8765/api/v1
Production: https://api.example.com/api/v1
```

## Authentication

All API requests (except `/auth/register` and `/auth/login`) require a Bearer token in the Authorization header:

```
Authorization: Bearer <token>
```

### POST /auth/register

Register a new user account.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "SecurePassword123!",
  "license_key": "XXXX-XXXX-XXXX-XXXX"
}
```

**Response (200 OK):**
```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "license_type": "yearly",
  "license_expires_at": "2025-12-31T23:59:59Z",
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

### POST /auth/login

Authenticate and receive access token.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "SecurePassword123!"
}
```

**Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

### POST /auth/refresh

Refresh expired access token.

**Request:**
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

---

## AI Providers

### POST /providers/configure

Add or update an AI provider configuration.

**Request:**
```json
{
  "provider_type": "openai",
  "display_name": "OpenAI Production",
  "api_key": "sk-proj-...",
  "organization_id": "org-...",
  "rate_limits": {
    "requests_per_minute": 500,
    "tokens_per_minute": 150000
  },
  "default_model": "gpt-4-turbo-2024-04-09"
}
```

**Response (201 Created):**
```json
{
  "provider_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "provider_type": "openai",
  "display_name": "OpenAI Production",
  "default_model": "gpt-4-turbo-2024-04-09",
  "enabled": true,
  "created_at": "2025-11-10T14:30:00Z",
  "available_models": [
    {
      "model_id": "gpt-4-turbo-2024-04-09",
      "display_name": "GPT-4 Turbo",
      "context_length": 128000,
      "supports_streaming": true
    },
    {
      "model_id": "gpt-4o",
      "display_name": "GPT-4o",
      "context_length": 128000,
      "supports_streaming": true
    }
  ]
}
```

### GET /providers/list

Retrieve all configured providers.

**Response (200 OK):**
```json
{
  "providers": [
    {
      "provider_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
      "provider_type": "openai",
      "display_name": "OpenAI Production",
      "default_model": "gpt-4-turbo-2024-04-09",
      "enabled": true,
      "last_validated": "2025-11-10T14:30:00Z",
      "status": "healthy"
    },
    {
      "provider_id": "8d0f7780-8536-51ef-b058-f18gd2g01bf8",
      "provider_type": "anthropic",
      "display_name": "Anthropic Claude",
      "default_model": "claude-3-5-sonnet-20241022",
      "enabled": true,
      "last_validated": "2025-11-10T10:15:00Z",
      "status": "healthy"
    }
  ],
  "total_count": 2
}
```

### POST /providers/test

Test provider credentials and connectivity.

**Request:**
```json
{
  "provider_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7"
}
```

**Response (200 OK):**
```json
{
  "provider_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "status": "success",
  "response_time_ms": 234,
  "test_completion": "This is a test response from the AI provider.",
  "available_models_count": 12,
  "rate_limit_status": {
    "requests_remaining": 498,
    "tokens_remaining": 149850
  }
}
```

### GET /providers/{provider_id}/models

Get all available models for a specific provider.

**Response (200 OK):**
```json
{
  "provider_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "provider_type": "openai",
  "models": [
    {
      "model_id": "gpt-4-turbo-2024-04-09",
      "display_name": "GPT-4 Turbo",
      "context_length": 128000,
      "max_output_tokens": 4096,
      "supports_streaming": true,
      "supports_functions": true,
      "supports_vision": true,
      "cost_per_1k_input": 0.01,
      "cost_per_1k_output": 0.03,
      "recommended_for": ["long_form", "research", "complex_reasoning"]
    },
    {
      "model_id": "gpt-4o-mini",
      "display_name": "GPT-4o Mini",
      "context_length": 128000,
      "max_output_tokens": 16384,
      "supports_streaming": true,
      "supports_functions": true,
      "supports_vision": true,
      "cost_per_1k_input": 0.00015,
      "cost_per_1k_output": 0.0006,
      "recommended_for": ["bulk_generation", "cost_efficiency"]
    }
  ],
  "last_updated": "2025-11-10T00:00:00Z"
}
```

---

## Content Generation

### POST /generate/single

Generate a single article.

**Request:**
```json
{
  "topic": "Benefits of Intermittent Fasting",
  "keywords": ["intermittent fasting", "health benefits", "weight loss"],
  "outline_template_id": "550e8400-e29b-41d4-a716-446655440001",
  "word_count_range": {
    "min": 1500,
    "max": 2000
  },
  "tone": "authoritative",
  "model_config": {
    "provider_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
    "model": "gpt-4-turbo-2024-04-09",
    "temperature": 0.7,
    "max_tokens": 4096
  },
  "seo_optimization": {
    "keyword_density": 0.02,
    "include_meta_description": true,
    "internal_links_count": 3,
    "external_links_count": 5
  },
  "content_research": {
    "serp_scraping": true,
    "fact_checking": true,
    "citation_style": "inline"
  },
  "include_images": true,
  "images_per_article": 2,
  "include_faqs": true,
  "output_format": "html"
}
```

**Response (200 OK):**
```json
{
  "article_id": "9f1a2b3c-4d5e-6f7g-8h9i-0j1k2l3m4n5o",
  "title": "The Complete Guide to Intermittent Fasting: Science-Backed Benefits",
  "content": "<html>...</html>",
  "word_count": 1847,
  "meta_description": "Discover the proven health benefits of intermittent fasting...",
  "focus_keyword": "intermittent fasting",
  "readability_score": 65.2,
  "seo_score": 87,
  "images": [
    {
      "image_id": "img-001",
      "url": "https://storage.example.com/images/img-001.jpg",
      "alt_text": "Person checking their watch for intermittent fasting schedule"
    }
  ],
  "citations": [
    {
      "citation_id": 1,
      "claim": "Intermittent fasting can increase lifespan by 30%",
      "source_url": "https://pubmed.ncbi.nlm.nih.gov/12345678/",
      "source_title": "Effects of Intermittent Fasting on Health and Longevity"
    }
  ],
  "internal_links": [
    {
      "anchor_text": "weight loss strategies",
      "url": "/weight-loss-guide"
    }
  ],
  "generation_stats": {
    "total_time_seconds": 45.3,
    "tokens_used": {
      "input": 2340,
      "output": 3890
    },
    "estimated_cost": 0.14
  },
  "created_at": "2025-11-10T14:45:00Z"
}
```

### POST /generate/stream

Stream article generation in real-time.

**Request:**
```json
{
  "topic": "Benefits of Intermittent Fasting",
  "model_config": {
    "provider_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
    "model": "gpt-4-turbo-2024-04-09",
    "temperature": 0.7
  },
  "word_count_range": {
    "min": 1000,
    "max": 1500
  }
}
```

**Response (Server-Sent Events):**
```
data: {"type": "status", "message": "Starting article generation..."}

data: {"type": "section", "section": "title", "content": "The Complete Guide"}

data: {"type": "content", "content": "Intermittent fasting has become"}

data: {"type": "content", "content": " one of the most popular"}

data: {"type": "progress", "current_words": 156, "target_words": 1500}

...

data: {"type": "complete", "article_id": "9f1a2b3c-4d5e-6f7g-8h9i-0j1k2l3m4n5o", "word_count": 1523}
```

---

## Bulk Workflows

### POST /workflows/bulk-articles/create

Create a bulk article generation job.

**Request:**
```json
{
  "job_name": "Health Blog - November Batch",
  "article_count": 50,
  "structure_template_id": "550e8400-e29b-41d4-a716-446655440001",
  "keywords": [
    {
      "primary": "intermittent fasting",
      "secondary": ["health benefits", "weight loss", "metabolism"],
      "article_type": "guide"
    },
    {
      "primary": "keto diet",
      "secondary": ["low carb", "ketosis", "meal plan"],
      "article_type": "guide"
    }
  ],
  "tone": "authoritative",
  "word_count_range": {
    "min": 1500,
    "max": 2000
  },
  "include_images": true,
  "images_per_article": 2,
  "include_faqs": true,
  "seo_optimization": {
    "keyword_density": 0.02,
    "header_structure": true,
    "meta_description": true,
    "internal_links_count": 3,
    "external_links_count": 5
  },
  "content_research": {
    "serp_scraping": true,
    "competitor_analysis": true,
    "fact_checking": true,
    "citation_style": "inline"
  },
  "model_config": {
    "provider_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
    "model": "gpt-4-turbo-2024-04-09",
    "temperature": 0.7
  },
  "output_format": "html",
  "wordpress_config": {
    "enabled": true,
    "site_id": "wp-site-001",
    "status": "scheduled",
    "schedule_interval": 720,
    "category_ids": [5, 12],
    "tags": ["health", "nutrition"]
  }
}
```

**Response (202 Accepted):**
```json
{
  "job_id": "job-bulk-001",
  "job_name": "Health Blog - November Batch",
  "job_type": "bulk_articles",
  "status": "queued",
  "total_items": 50,
  "completed_items": 0,
  "estimated_completion_time": "2025-11-10T18:30:00Z",
  "estimated_cost": {
    "api_cost": 7.50,
    "currency": "USD"
  },
  "created_at": "2025-11-10T15:00:00Z"
}
```

### GET /workflows/bulk-articles/{job_id}/status

Get the status of a bulk job.

**Response (200 OK):**
```json
{
  "job_id": "job-bulk-001",
  "job_name": "Health Blog - November Batch",
  "job_type": "bulk_articles",
  "status": "processing",
  "total_items": 50,
  "completed_items": 23,
  "failed_items": 1,
  "progress_percentage": 46,
  "current_task": "Generating article #24: 'Keto Diet Meal Plan'",
  "started_at": "2025-11-10T15:00:05Z",
  "estimated_completion_time": "2025-11-10T16:45:00Z",
  "elapsed_time_seconds": 1245,
  "estimated_remaining_seconds": 1455,
  "costs_incurred": {
    "api_cost": 3.45,
    "currency": "USD"
  },
  "errors": [
    {
      "article_index": 15,
      "keyword": "paleo diet basics",
      "error": "Rate limit exceeded",
      "retry_scheduled": true
    }
  ]
}
```

### GET /workflows/bulk-articles/{job_id}/results

Retrieve completed articles from a bulk job.

**Query Parameters:**
- `page` (integer, default: 1)
- `per_page` (integer, default: 20, max: 100)
- `status` (string: "completed" | "failed", optional)

**Response (200 OK):**
```json
{
  "job_id": "job-bulk-001",
  "total_articles": 50,
  "completed_articles": 49,
  "failed_articles": 1,
  "articles": [
    {
      "article_id": "article-001",
      "title": "The Complete Guide to Intermittent Fasting",
      "status": "completed",
      "word_count": 1876,
      "created_at": "2025-11-10T15:05:00Z",
      "wordpress_published": true,
      "wordpress_url": "https://healthblog.com/intermittent-fasting-guide"
    },
    {
      "article_id": "article-002",
      "title": "Keto Diet for Beginners: Everything You Need to Know",
      "status": "completed",
      "word_count": 1654,
      "created_at": "2025-11-10T15:12:00Z",
      "wordpress_published": true,
      "wordpress_url": "https://healthblog.com/keto-diet-beginners"
    }
  ],
  "pagination": {
    "page": 1,
    "per_page": 20,
    "total_pages": 3
  }
}
```

### POST /workflows/bulk-rewrite/create

Create a bulk rewrite job.

**Request:**
```json
{
  "job_name": "Competitor Content Rewrite - November",
  "source_type": "urls",
  "sources": [
    {
      "url": "https://competitor.com/article-1",
      "preserve_keywords": ["intermittent fasting", "health benefits"]
    },
    {
      "url": "https://competitor.com/article-2",
      "preserve_keywords": ["keto diet", "weight loss"]
    }
  ],
  "rewrite_level": "heavy",
  "preserve_structure": false,
  "originality_target": 0.95,
  "humanization": {
    "enabled": true,
    "style_profile_id": "style-001",
    "remove_ai_phrases": true,
    "vary_sentence_structure": true,
    "add_personality": true
  },
  "seo_preservation": {
    "maintain_keyword_density": true,
    "preserve_headers": false,
    "preserve_internal_links": false
  },
  "model_config": {
    "provider_id": "8d0f7780-8536-51ef-b058-f18gd2g01bf8",
    "model": "claude-3-5-sonnet-20241022",
    "temperature": 0.8
  },
  "output_format": "html"
}
```

**Response (202 Accepted):**
```json
{
  "job_id": "job-rewrite-001",
  "job_name": "Competitor Content Rewrite - November",
  "job_type": "bulk_rewrite",
  "status": "queued",
  "total_items": 2,
  "estimated_completion_time": "2025-11-10T15:30:00Z",
  "created_at": "2025-11-10T15:00:00Z"
}
```

### POST /workflows/product-roundups/create

Create bulk product roundup articles.

**Request:**
```json
{
  "job_name": "Best Kitchen Gadgets - Affiliate Roundups",
  "roundup_count": 10,
  "products_per_roundup": 10,
  "product_source": "amazon",
  "product_data": [
    {
      "asin": "B07XYZ1234",
      "product_name": "Premium Chef Knife",
      "price": 79.99,
      "rating": 4.7,
      "features": [
        "High-carbon stainless steel",
        "8-inch blade",
        "Ergonomic handle"
      ],
      "affiliate_link": "https://amzn.to/xyz123",
      "image_url": "https://m.media-amazon.com/images/I/xyz.jpg"
    }
  ],
  "table_format": "aawp",
  "table_template": {
    "show_images": true,
    "show_rating": true,
    "show_price": true,
    "show_cta_button": true,
    "cta_text": "Check Price on Amazon"
  },
  "article_structure": {
    "intro_prompt": "Write an engaging introduction about kitchen gadgets that make cooking easier",
    "product_description_prompt": "For each product, describe its key features, pros and cons",
    "comparison_section": true,
    "buying_guide": true,
    "conclusion_prompt": "Summarize the best options for different budgets"
  },
  "seo_config": {
    "keyword_density": 0.02,
    "meta_description": true,
    "internal_links_count": 2,
    "external_links_count": 3
  },
  "model_config": {
    "provider_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
    "model": "gpt-4-turbo-2024-04-09",
    "temperature": 0.7
  }
}
```

**Response (202 Accepted):**
```json
{
  "job_id": "job-roundup-001",
  "job_name": "Best Kitchen Gadgets - Affiliate Roundups",
  "job_type": "product_roundup",
  "status": "queued",
  "total_items": 10,
  "estimated_completion_time": "2025-11-10T16:00:00Z",
  "created_at": "2025-11-10T15:00:00Z"
}
```

### POST /workflows/local-seo/create

Generate local SEO pages in bulk.

**Request:**
```json
{
  "job_name": "Plumbing Services - 25 Cities",
  "business_name": "Smith Plumbing Co.",
  "services": [
    "Emergency Plumbing",
    "Drain Cleaning",
    "Water Heater Installation",
    "Pipe Repair",
    "Leak Detection"
  ],
  "locations": [
    {
      "city": "Austin",
      "state": "Texas",
      "zip": "78701",
      "coordinates": {"lat": 30.2672, "lng": -97.7431}
    },
    {
      "city": "Dallas",
      "state": "Texas",
      "zip": "75201",
      "coordinates": {"lat": 32.7767, "lng": -96.7970}
    }
  ],
  "max_pages": 125,
  "page_template": {
    "title_format": "{service} in {city}, {state} | {business_name}",
    "sections": [
      {
        "type": "hero",
        "prompt": "Create a compelling hero section for {service} in {city}"
      },
      {
        "type": "service_description",
        "prompt": "Describe the {service} service specifically for {city} residents"
      },
      {
        "type": "location_info",
        "include_map": true,
        "include_directions": true
      },
      {
        "type": "testimonials",
        "count": 3
      },
      {
        "type": "faq",
        "questions_per_page": 5
      },
      {
        "type": "cta",
        "cta_text": "Call Now for 24/7 Service",
        "cta_link": "tel:+15125551234"
      }
    ]
  },
  "schema_markup": {
    "enabled": true,
    "organization": {
      "name": "Smith Plumbing Co.",
      "phone": "+15125551234",
      "address": "123 Main St, Austin, TX 78701"
    },
    "local_business": {
      "type": "Plumber",
      "price_range": "$$"
    }
  },
  "internal_linking": {
    "link_to_parent_service": true,
    "link_to_nearby_locations": true,
    "max_links": 5
  },
  "model_config": {
    "provider_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
    "model": "gpt-4o-mini",
    "temperature": 0.7
  }
}
```

**Response (202 Accepted):**
```json
{
  "job_id": "job-local-seo-001",
  "job_name": "Plumbing Services - 25 Cities",
  "job_type": "local_seo",
  "status": "queued",
  "total_items": 125,
  "pages_breakdown": {
    "service_city_combinations": 125,
    "unique_services": 5,
    "unique_locations": 25
  },
  "estimated_completion_time": "2025-11-10T17:30:00Z",
  "created_at": "2025-11-10T15:00:00Z"
}
```

---

## SEO & Research

### POST /serp/scrape

Scrape SERP results for keyword research.

**Request:**
```json
{
  "platform": "google",
  "query": "best intermittent fasting methods",
  "location": "United States",
  "language": "en",
  "result_count": 20,
  "scrape_options": {
    "organic_results": true,
    "featured_snippet": true,
    "people_also_ask": true,
    "related_searches": true,
    "video_results": true
  },
  "third_party_api": {
    "enabled": false
  },
  "cache_duration": 86400
}
```

**Response (200 OK):**
```json
{
  "query": "best intermittent fasting methods",
  "scraped_at": "2025-11-10T15:00:00Z",
  "results": [
    {
      "position": 1,
      "title": "7 Best Intermittent Fasting Methods for Weight Loss",
      "url": "https://healthline.com/nutrition/intermittent-fasting-methods",
      "snippet": "Intermittent fasting is an eating pattern that cycles between periods of fasting and eating...",
      "domain": "healthline.com",
      "word_count": 2340
    },
    {
      "position": 2,
      "title": "Intermittent Fasting: What is it, and how does it work?",
      "url": "https://hopkinsmedicine.org/health/wellness-and-prevention/intermittent-fasting",
      "snippet": "There are several different ways to do intermittent fasting, but they are all based on...",
      "domain": "hopkinsmedicine.org",
      "word_count": 1890
    }
  ],
  "featured_snippet": {
    "type": "list",
    "content": "1. 16/8 Method\n2. 5:2 Diet\n3. Eat-Stop-Eat\n4. Alternate-Day Fasting\n5. Warrior Diet",
    "source_url": "https://healthline.com/nutrition/intermittent-fasting-methods"
  },
  "people_also_ask": [
    {
      "question": "What is the best intermittent fasting schedule?",
      "answer": "The 16/8 method is the most popular and sustainable for beginners...",
      "source_url": "https://healthline.com/nutrition/intermittent-fasting-guide"
    },
    {
      "question": "How long does it take to see results from intermittent fasting?",
      "answer": "Most people begin to see results within 2-4 weeks...",
      "source_url": "https://health.clevelandclinic.org/intermittent-fasting"
    }
  ],
  "related_searches": [
    "intermittent fasting for women",
    "16/8 intermittent fasting",
    "intermittent fasting results",
    "intermittent fasting meal plan"
  ],
  "insights": {
    "common_keywords": [
      "weight loss", "health benefits", "eating window",
      "fasting period", "metabolism", "autophagy"
    ],
    "average_word_count": 2115,
    "content_types": ["guide", "how-to", "listicle", "scientific"],
    "suggested_headings": [
      "What is Intermittent Fasting?",
      "Types of Intermittent Fasting",
      "Health Benefits",
      "How to Get Started",
      "Common Mistakes to Avoid"
    ]
  }
}
```

### POST /research/fact-check

Fact-check content and add citations.

**Request:**
```json
{
  "content": "Intermittent fasting can increase lifespan by up to 30% according to recent studies. It also improves insulin sensitivity and promotes autophagy, the body's cellular cleaning process.",
  "check_level": "thorough",
  "require_citations": true,
  "citation_style": "inline",
  "trusted_domains": ["pubmed.gov", "nih.gov", "nature.com", "sciencedirect.com"],
  "date_range": {
    "start": "2020-01-01",
    "end": "2025-11-10"
  }
}
```

**Response (200 OK):**
```json
{
  "original_content": "Intermittent fasting can increase lifespan by up to 30%...",
  "fact_checked_content": "Intermittent fasting can increase lifespan by up to 30% in animal studies [1]. It also improves insulin sensitivity [2] and promotes autophagy, the body's cellular cleaning process [3].",
  "citations": [
    {
      "citation_id": 1,
      "claim": "increase lifespan by up to 30%",
      "source_title": "Effects of Intermittent Fasting on Health, Aging, and Disease",
      "source_url": "https://pubmed.ncbi.nlm.nih.gov/31881139/",
      "author": "de Cabo R, Mattson MP",
      "publication_date": "2019-12-26",
      "credibility_score": 0.95,
      "citation_format": {
        "inline": "[1]",
        "footnote": "¹ de Cabo R, Mattson MP. (2019). Effects of Intermittent Fasting on Health, Aging, and Disease. N Engl J Med.",
        "apa": "de Cabo, R., & Mattson, M. P. (2019). Effects of intermittent fasting on health, aging, and disease. New England Journal of Medicine, 381(26), 2541-2551."
      }
    },
    {
      "citation_id": 2,
      "claim": "improves insulin sensitivity",
      "source_title": "Intermittent Fasting and Metabolic Health",
      "source_url": "https://pubmed.ncbi.nlm.nih.gov/32060194/",
      "author": "Vasim I, et al.",
      "publication_date": "2020-02-15",
      "credibility_score": 0.92,
      "citation_format": {
        "inline": "[2]",
        "footnote": "² Vasim I, et al. (2020). Intermittent Fasting and Metabolic Health. Nutrients."
      }
    }
  ],
  "uncitable_claims": [],
  "credibility_assessment": {
    "overall_score": 0.94,
    "verified_claims": 3,
    "unverified_claims": 0
  }
}
```

### POST /youtube/auto-embed

Automatically find and embed relevant YouTube videos.

**Request:**
```json
{
  "article_content": "<h1>The Complete Guide to Intermittent Fasting</h1><p>Intermittent fasting...</p>",
  "search_keywords": ["intermittent fasting tutorial", "how to start intermittent fasting"],
  "video_count": 2,
  "placement": "after_intro",
  "filters": {
    "min_views": 10000,
    "max_duration": 900,
    "upload_date": "last_year",
    "sort_by": "relevance"
  },
  "embed_style": "iframe",
  "responsive": true
}
```

**Response (200 OK):**
```json
{
  "videos_found": 2,
  "videos": [
    {
      "video_id": "dQw4w9WgXcQ",
      "title": "Intermittent Fasting for Beginners - Complete Guide",
      "channel": "Health & Wellness",
      "duration_seconds": 720,
      "view_count": 1234567,
      "published_at": "2024-06-15T10:00:00Z",
      "thumbnail_url": "https://i.ytimg.com/vi/dQw4w9WgXcQ/maxresdefault.jpg",
      "embed_code": "<iframe width=\"560\" height=\"315\" src=\"https://www.youtube.com/embed/dQw4w9WgXcQ\" frameborder=\"0\" allowfullscreen></iframe>"
    }
  ],
  "updated_content": "<h1>The Complete Guide to Intermittent Fasting</h1><p>Intermittent fasting...</p><div class=\"youtube-embed\"><iframe...</iframe></div>"
}
```

---

## WordPress Integration

### POST /wordpress/sites/add

Add a WordPress site connection.

**Request:**
```json
{
  "site_name": "Health Blog",
  "site_url": "https://healthblog.com",
  "auth_method": "application_password",
  "credentials": {
    "username": "admin",
    "application_password": "xxxx xxxx xxxx xxxx xxxx xxxx"
  },
  "default_settings": {
    "post_status": "draft",
    "default_category": 5,
    "default_tags": ["health", "wellness"],
    "author_id": 1,
    "enable_comments": false
  }
}
```

**Response (201 Created):**
```json
{
  "site_id": "wp-site-001",
  "site_name": "Health Blog",
  "site_url": "https://healthblog.com",
  "status": "connected",
  "wordpress_version": "6.4.2",
  "feature_support": {
    "gutenberg": true,
    "featured_images": true,
    "custom_fields": true,
    "yoast_seo": true,
    "rank_math": false
  },
  "created_at": "2025-11-10T15:00:00Z"
}
```

### POST /wordpress/publish

Publish articles to WordPress.

**Request:**
```json
{
  "site_id": "wp-site-001",
  "articles": [
    {
      "article_id": "article-001",
      "title": "The Complete Guide to Intermittent Fasting",
      "content": "<html>...</html>",
      "excerpt": "Learn everything about intermittent fasting...",
      "status": "scheduled",
      "scheduled_date": "2025-11-15T08:00:00Z",
      "categories": ["Health", "Nutrition"],
      "tags": ["intermittent fasting", "weight loss"],
      "featured_image_id": "img-001",
      "seo_meta": {
        "meta_title": "Complete Guide to Intermittent Fasting | 2025 Updated",
        "meta_description": "Discover the science-backed benefits of intermittent fasting...",
        "focus_keyword": "intermittent fasting",
        "canonical_url": "https://healthblog.com/intermittent-fasting-guide"
      }
    }
  ]
}
```

**Response (200 OK):**
```json
{
  "published_count": 1,
  "failed_count": 0,
  "results": [
    {
      "article_id": "article-001",
      "wordpress_post_id": 1234,
      "status": "scheduled",
      "wordpress_url": "https://healthblog.com/intermittent-fasting-guide",
      "scheduled_date": "2025-11-15T08:00:00Z",
      "published_at": "2025-11-10T15:05:00Z"
    }
  ]
}
```

---

## Content Refinement

### POST /styles/train

Train a new style profile from sample text.

**Request:**
```json
{
  "style_name": "Tech Blog - Casual Tone",
  "training_samples": [
    {
      "text": "Hey there! Let's dive into the world of AI. You've probably heard the buzz about ChatGPT...",
      "word_count": 1500,
      "source": "Sample blog post 1"
    },
    {
      "text": "Alright folks, buckle up! Today we're talking about the latest in machine learning...",
      "word_count": 1800,
      "source": "Sample blog post 2"
    }
  ],
  "analysis_depth": "advanced",
  "features_to_extract": [
    "sentence_structure",
    "vocabulary_level",
    "tone",
    "punctuation_patterns",
    "paragraph_length",
    "transition_words",
    "formality_level",
    "passive_voice_frequency",
    "contraction_usage"
  ]
}
```

**Response (201 Created):**
```json
{
  "style_id": "style-001",
  "style_name": "Tech Blog - Casual Tone",
  "trained_at": "2025-11-10T15:00:00Z",
  "sample_count": 2,
  "total_words": 3300,
  "profile": {
    "average_sentence_length": 14.2,
    "sentence_length_variance": 6.8,
    "average_paragraph_length": 3.5,
    "vocabulary": {
      "unique_word_ratio": 0.68,
      "readability_score": 58.3
    },
    "tone_markers": {
      "formality": 0.35,
      "enthusiasm": 0.78,
      "assertiveness": 0.62
    },
    "syntax_patterns": {
      "passive_voice_percent": 5.2,
      "contraction_percent": 18.5,
      "question_percent": 8.3,
      "exclamation_percent": 4.7
    },
    "common_phrases": [
      "let's dive into",
      "you've probably heard",
      "buckle up",
      "the thing is"
    ]
  },
  "ai_prompt": "Write in a casual, enthusiastic tech blog style. Use short sentences (avg 14 words). Include frequent contractions (18%). Address reader directly with 'you'. Use informal transitions like 'let's dive into' and 'the thing is'..."
}
```

### POST /humanization/nuke-ai-phrases

Remove common AI-generated phrases.

**Request:**
```json
{
  "content": "It's important to note that intermittent fasting has gained significant attention in recent years. In today's digital age, many people are looking to navigate the landscape of health and wellness. Let's delve into the key aspects...",
  "detection_level": "moderate",
  "replacement_strategy": "context_aware",
  "preserve_meaning": true
}
```

**Response (200 OK):**
```json
{
  "original_content": "It's important to note that intermittent fasting has gained significant attention...",
  "cleaned_content": "Intermittent fasting has become increasingly popular. Many people seek better health and wellness strategies. Here are the key aspects...",
  "changes_made": [
    {
      "original_phrase": "It's important to note that",
      "replacement": "",
      "position": 0,
      "confidence": 0.95
    },
    {
      "original_phrase": "In today's digital age",
      "replacement": "",
      "position": 78,
      "confidence": 0.92
    },
    {
      "original_phrase": "navigate the landscape of",
      "replacement": "seek",
      "position": 125,
      "confidence": 0.88
    },
    {
      "original_phrase": "Let's delve into",
      "replacement": "Here are",
      "position": 178,
      "confidence": 0.90
    }
  ],
  "phrases_removed": 4,
  "ai_likelihood_before": 0.87,
  "ai_likelihood_after": 0.34
}
```

### POST /humanization/humanize

Apply comprehensive humanization to content.

**Request:**
```json
{
  "content": "Intermittent fasting represents a dietary approach that involves cycling between periods of eating and fasting...",
  "humanization_level": "medium",
  "techniques": {
    "remove_ai_phrases": true,
    "vary_sentence_structure": true,
    "add_colloquialisms": true,
    "introduce_minor_imperfections": false,
    "add_personal_touches": true,
    "use_contractions": true,
    "break_grammar_rules_slightly": false
  },
  "style_profile_id": "style-001",
  "target_ai_score": 0.25,
  "preserve_keywords": ["intermittent fasting", "health benefits"],
  "preserve_facts": true
}
```

**Response (200 OK):**
```json
{
  "original_content": "Intermittent fasting represents a dietary approach...",
  "humanized_content": "You've probably heard about intermittent fasting by now. It's basically an eating pattern where you alternate between eating and not eating. Simple, right? But here's the thing—there's more to it than just skipping meals...",
  "changes_applied": {
    "sentences_restructured": 8,
    "contractions_added": 5,
    "colloquialisms_added": 3,
    "personal_touches_added": 2
  },
  "ai_detection_scores": {
    "before": 0.89,
    "after": 0.23
  },
  "readability": {
    "before": 68.2,
    "after": 72.5
  }
}
```

---

## Image Generation

### POST /images/generate

Generate a single image.

**Request:**
```json
{
  "provider": "openai",
  "model": "dall-e-3",
  "prompt": "A person checking their smartwatch during intermittent fasting, healthy meal prep in background, bright natural lighting, professional photography style",
  "aspect_ratio": "16:9",
  "quality": "hd",
  "style_preset": "natural",
  "article_id": "article-001",
  "auto_embed": true,
  "embed_position": "featured"
}
```

**Response (200 OK):**
```json
{
  "image_id": "img-001",
  "provider": "openai",
  "model": "dall-e-3",
  "prompt": "A person checking their smartwatch...",
  "file_path": "/storage/images/2025/11/10/img-001.png",
  "file_size": 2457600,
  "width": 1920,
  "height": 1080,
  "format": "png",
  "url": "https://storage.example.com/images/2025/11/10/img-001.png",
  "alt_text": "Person checking smartwatch timer for intermittent fasting with healthy meal prep",
  "created_at": "2025-11-10T15:00:00Z",
  "generation_time_seconds": 8.5,
  "cost": 0.04
}
```

### POST /images/batch-generate

Generate multiple images for bulk articles.

**Request:**
```json
{
  "provider": "stability",
  "model": "sdxl",
  "images": [
    {
      "prompt": "Healthy intermittent fasting meal on a plate",
      "article_id": "article-001",
      "aspect_ratio": "1:1"
    },
    {
      "prompt": "Clock showing eating window for 16/8 fasting",
      "article_id": "article-001",
      "aspect_ratio": "16:9"
    }
  ],
  "quality": "standard",
  "auto_optimize": true
}
```

**Response (202 Accepted):**
```json
{
  "batch_id": "batch-img-001",
  "total_images": 2,
  "status": "processing",
  "estimated_completion_time": "2025-11-10T15:05:00Z"
}
```

---

## Error Handling

### Error Response Format

All errors follow this structure:

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message",
    "details": {
      "field": "specific_field",
      "reason": "Detailed explanation"
    },
    "request_id": "req-12345",
    "timestamp": "2025-11-10T15:00:00Z"
  }
}
```

### Common Error Codes

| HTTP Status | Error Code | Description |
|-------------|------------|-------------|
| 400 | INVALID_REQUEST | Malformed request body |
| 401 | UNAUTHORIZED | Missing or invalid authentication token |
| 403 | FORBIDDEN | Insufficient permissions |
| 404 | NOT_FOUND | Resource not found |
| 409 | CONFLICT | Resource already exists |
| 422 | VALIDATION_ERROR | Request validation failed |
| 429 | RATE_LIMIT_EXCEEDED | Too many requests |
| 500 | INTERNAL_ERROR | Server error |
| 502 | PROVIDER_ERROR | AI provider API error |
| 503 | SERVICE_UNAVAILABLE | Service temporarily unavailable |

### Example Error Responses

**400 Bad Request:**
```json
{
  "error": {
    "code": "INVALID_REQUEST",
    "message": "Invalid article configuration",
    "details": {
      "field": "word_count_range.min",
      "reason": "Minimum word count must be less than maximum"
    },
    "request_id": "req-12345",
    "timestamp": "2025-11-10T15:00:00Z"
  }
}
```

**429 Rate Limit:**
```json
{
  "error": {
    "code": "RATE_LIMIT_EXCEEDED",
    "message": "API rate limit exceeded",
    "details": {
      "limit": 100,
      "remaining": 0,
      "reset_at": "2025-11-10T16:00:00Z"
    },
    "request_id": "req-12346",
    "timestamp": "2025-11-10T15:30:00Z"
  }
}
```

**502 Provider Error:**
```json
{
  "error": {
    "code": "PROVIDER_ERROR",
    "message": "AI provider API returned an error",
    "details": {
      "provider": "openai",
      "provider_error": "Rate limit exceeded",
      "retry_after": 60
    },
    "request_id": "req-12347",
    "timestamp": "2025-11-10T15:35:00Z"
  }
}
```

---

## Rate Limiting

### Rate Limit Headers

All responses include rate limit information:

```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1699632000
```

### Rate Limits by License Tier

| Tier | Requests/Minute | Bulk Jobs/Hour | Concurrent Jobs |
|------|-----------------|----------------|-----------------|
| Monthly | 100 | 10 | 5 |
| Yearly | 150 | 20 | 10 |
| Lifetime | 200 | 30 | 15 |
| Agency | 500 | 100 | 50 |

### WebSocket Events

For real-time updates, connect to WebSocket endpoint:

```
ws://localhost:8765/api/v1/ws?token=<access_token>
```

**Event Types:**
```json
{
  "event": "job.progress",
  "data": {
    "job_id": "job-bulk-001",
    "progress_percentage": 45,
    "current_task": "Generating article #23"
  }
}
```

```json
{
  "event": "job.completed",
  "data": {
    "job_id": "job-bulk-001",
    "total_items": 50,
    "completed_items": 50,
    "failed_items": 0
  }
}
```

```json
{
  "event": "error",
  "data": {
    "job_id": "job-bulk-001",
    "error": "Rate limit exceeded",
    "retry_scheduled": true
  }
}
```

---

## Pagination

List endpoints support pagination:

**Query Parameters:**
- `page` (integer, default: 1)
- `per_page` (integer, default: 20, max: 100)
- `sort_by` (string, e.g., "created_at", "word_count")
- `order` (string: "asc" | "desc")

**Response Format:**
```json
{
  "data": [...],
  "pagination": {
    "page": 1,
    "per_page": 20,
    "total_items": 150,
    "total_pages": 8,
    "has_next": true,
    "has_previous": false
  }
}
```

---

This API specification provides complete request/response examples for all major endpoints in the AI Writing Assistant platform.
