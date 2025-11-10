"""
Content generation endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
import time

from app.core.database import get_db
from app.api.v1.models.user import User
from app.api.v1.models.article import Article
from app.api.v1.schemas import ArticleGenerationRequest, ArticleResponse
from app.api.v1.endpoints.auth import get_current_user
from app.services.ai_providers.provider_manager import ProviderManager
from app.services.ai_providers.base import ModelConfig as BaseModelConfig

router = APIRouter()


@router.post("/single", response_model=ArticleResponse)
async def generate_single_article(
    request: ArticleGenerationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Generate a single article

    Args:
        request: Article generation request
        current_user: Current authenticated user
        db: Database session

    Returns:
        Generated article
    """
    # Initialize provider manager
    manager = ProviderManager(db)

    # Create model config
    model_config = BaseModelConfig(
        model=request.model_config.model,
        temperature=request.model_config.temperature,
        max_tokens=request.model_config.max_tokens,
        top_p=request.model_config.top_p,
        frequency_penalty=request.model_config.frequency_penalty,
        presence_penalty=request.model_config.presence_penalty
    )

    # Build prompt
    keywords_str = ", ".join(request.keywords)
    prompt = f"""Write a comprehensive {request.tone.value} article about "{request.topic}".

Target keywords: {keywords_str}
Word count: {request.word_count_min}-{request.word_count_max} words

Requirements:
- Write in {request.tone.value} tone
- Include the target keywords naturally
- Create engaging and informative content
- Use proper structure with introduction, body, and conclusion
{"- Include an FAQ section" if request.include_faqs else ""}

Format the output in {request.output_format.value} format.

Begin writing the article now:"""

    # Generate content
    start_time = time.time()

    try:
        response = await manager.generate_text(
            provider_id=request.model_config.provider_id,
            prompt=prompt,
            config=model_config
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Content generation failed: {str(e)}"
        )

    generation_time = time.time() - start_time

    # Extract title (first line)
    lines = response.text.strip().split("\n")
    title = lines[0].strip("#").strip() if lines else request.topic
    content = "\n".join(lines[1:]).strip() if len(lines) > 1 else response.text

    # Count words
    word_count = len(content.split())

    # Generate meta description (first 160 chars)
    meta_description = content[:160].rsplit(" ", 1)[0] + "..." if len(content) > 160 else content

    # Create article record
    article = Article(
        user_id=current_user.user_id,
        title=title,
        content=content,
        format=request.output_format.value,
        word_count=word_count,
        status="generated",
        meta_title=title[:60],
        meta_description=meta_description,
        focus_keyword=request.keywords[0] if request.keywords else None,
        model_used=response.model,
        tokens_used=response.tokens_used,
        generation_time_seconds=generation_time,
        estimated_cost=response.cost,
        keywords=request.keywords
    )

    db.add(article)
    db.commit()
    db.refresh(article)

    return ArticleResponse(
        article_id=article.article_id,
        title=article.title,
        content=article.content,
        word_count=article.word_count,
        meta_description=article.meta_description,
        focus_keyword=article.focus_keyword,
        seo_score=None,
        readability_score=None,
        generation_stats={
            "total_time_seconds": generation_time,
            "tokens_used": response.tokens_used,
            "estimated_cost": response.cost,
            "model": response.model
        },
        created_at=article.created_at
    )
