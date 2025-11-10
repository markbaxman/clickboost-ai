"""
AI Provider management endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID

from app.core.database import get_db
from app.core.security import encryption_service
from app.api.v1.models.user import User
from app.api.v1.models.provider import AIProvider
from app.api.v1.schemas import ProviderCreate, ProviderResponse
from app.api.v1.endpoints.auth import get_current_user
from app.services.ai_providers.provider_manager import ProviderManager

router = APIRouter()


@router.post("/configure", response_model=ProviderResponse, status_code=status.HTTP_201_CREATED)
async def configure_provider(
    provider_data: ProviderCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Add or update AI provider configuration

    Args:
        provider_data: Provider configuration data
        current_user: Current authenticated user
        db: Database session

    Returns:
        Provider configuration
    """
    # Encrypt API key
    encrypted_key = encryption_service.encrypt(provider_data.api_key)

    # Create provider
    new_provider = AIProvider(
        user_id=current_user.user_id,
        provider_type=provider_data.provider_type.value,
        display_name=provider_data.display_name,
        api_key_encrypted=encrypted_key,
        api_endpoint=provider_data.api_endpoint,
        organization_id=provider_data.organization_id,
        rate_limits=provider_data.rate_limits or {"requests_per_minute": 60},
        default_model=provider_data.default_model
    )

    db.add(new_provider)
    db.commit()
    db.refresh(new_provider)

    return ProviderResponse(
        provider_id=new_provider.provider_id,
        provider_type=new_provider.provider_type,
        display_name=new_provider.display_name,
        default_model=new_provider.default_model,
        enabled=new_provider.enabled,
        created_at=new_provider.created_at,
        last_validated=new_provider.last_validated
    )


@router.get("/list", response_model=List[ProviderResponse])
async def list_providers(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get list of configured providers

    Args:
        current_user: Current authenticated user
        db: Database session

    Returns:
        List of providers
    """
    providers = db.query(AIProvider).filter(
        AIProvider.user_id == current_user.user_id
    ).all()

    return [
        ProviderResponse(
            provider_id=p.provider_id,
            provider_type=p.provider_type,
            display_name=p.display_name,
            default_model=p.default_model,
            enabled=p.enabled,
            created_at=p.created_at,
            last_validated=p.last_validated
        )
        for p in providers
    ]


@router.post("/test")
async def test_provider(
    provider_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Test provider connection

    Args:
        provider_id: Provider UUID
        current_user: Current authenticated user
        db: Database session

    Returns:
        Test result
    """
    # Verify provider belongs to user
    provider = db.query(AIProvider).filter(
        AIProvider.provider_id == provider_id,
        AIProvider.user_id == current_user.user_id
    ).first()

    if not provider:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Provider not found"
        )

    # Test provider
    manager = ProviderManager(db)
    result = await manager.test_provider(provider_id)

    # Update last_validated if successful
    if result["status"] == "success":
        from datetime import datetime
        provider.last_validated = datetime.utcnow()
        db.commit()

    return result


@router.delete("/{provider_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_provider(
    provider_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete provider

    Args:
        provider_id: Provider UUID
        current_user: Current authenticated user
        db: Database session
    """
    provider = db.query(AIProvider).filter(
        AIProvider.provider_id == provider_id,
        AIProvider.user_id == current_user.user_id
    ).first()

    if not provider:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Provider not found"
        )

    db.delete(provider)
    db.commit()

    return {"message": "Provider deleted successfully"}
