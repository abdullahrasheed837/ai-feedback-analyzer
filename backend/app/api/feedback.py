from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.database import Feedback, Tenant
from app.models.schemas import FeedbackCreate, FeedbackResponse
from app.services.ai_processor import process_feedback_async
import json

router = APIRouter()

async def get_tenant_by_api_key(api_key: str = Header(...), db: Session = Depends(get_db)):
    """Validate API key and return tenant"""
    tenant = db.query(Tenant).filter(Tenant.api_key == api_key).first()
    if not tenant or not tenant.is_active:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return tenant

@router.post("/submit", response_model=dict)
async def submit_feedback(
    feedback_data: FeedbackCreate,
    tenant: Tenant = Depends(get_tenant_by_api_key),
    db: Session = Depends(get_db)
):
    """Submit feedback from widget"""
    
    # Create feedback record
    feedback = Feedback(
        tenant_id=tenant.id,
        text=feedback_data.text,
        user_id=feedback_data.user_id,
        user_email=feedback_data.user_email,
        page_url=feedback_data.page_url,
        metadata=feedback_data.metadata
    )
    
    db.add(feedback)
    db.commit()
    db.refresh(feedback)
    
    # Queue for AI processing
    process_feedback_async.delay(feedback.id)
    
    return {
        "message": "Feedback submitted successfully",
        "feedback_id": feedback.id,
        "status": "queued_for_processing"
    }

@router.get("/list", response_model=List[FeedbackResponse])
async def get_feedback(
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = None,
    tenant: Tenant = Depends(get_tenant_by_api_key),
    db: Session = Depends(get_db)
):
    """Get feedback list for tenant"""
    
    query = db.query(Feedback).filter(Feedback.tenant_id == tenant.id)
    
    if category:
        query = query.join(Feedback.category).filter(Category.name == category)
    
    feedback_items = query.offset(skip).limit(limit).all()
    
    return [
        FeedbackResponse(
            id=item.id,
            text=item.text,
            user_id=item.user_id,
            user_email=item.user_email,
            page_url=item.page_url,
            category=item.category.name if item.category else None,
            sentiment_score=item.sentiment_score,
            priority_score=item.priority_score,
            is_processed=item.is_processed,
            created_at=item.created_at
        )
        for item in feedback_items
    ]

@router.get("/{feedback_id}", response_model=FeedbackResponse)
async def get_feedback_by_id(
    feedback_id: int,
    tenant: Tenant = Depends(get_tenant_by_api_key),
    db: Session = Depends(get_db)
):
    """Get specific feedback item"""
    
    feedback = db.query(Feedback).filter(
        Feedback.id == feedback_id,
        Feedback.tenant_id == tenant.id
    ).first()
    
    if not feedback:
        raise HTTPException(status_code=404, detail="Feedback not found")
    
    return FeedbackResponse(
        id=feedback.id,
        text=feedback.text,
        user_id=feedback.user_id,
        user_email=feedback.user_email,
        page_url=feedback.page_url,
        category=feedback.category.name if feedback.category else None,
        sentiment_score=feedback.sentiment_score,
        priority_score=feedback.priority_score,
        is_processed=feedback.is_processed,
        created_at=feedback.created_at
    )