from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.database import get_db
from app.models.database import Feedback, Category, FeedbackCluster, Tenant
from app.models.schemas import FeedbackAnalytics
from app.api.feedback import get_tenant_by_api_key
from typing import Dict, Any, List

router = APIRouter()

@router.get("/dashboard", response_model=FeedbackAnalytics)
async def get_analytics_dashboard(
    tenant: Tenant = Depends(get_tenant_by_api_key),
    db: Session = Depends(get_db)
):
    """Get analytics dashboard data"""
    
    # Total feedback count
    total_feedback = db.query(func.count(Feedback.id)).filter(
        Feedback.tenant_id == tenant.id
    ).scalar()
    
    # Processed feedback count
    processed_feedback = db.query(func.count(Feedback.id)).filter(
        Feedback.tenant_id == tenant.id,
        Feedback.is_processed == True
    ).scalar()
    
    # Categories breakdown
    categories_data = db.query(
        Category.name,
        func.count(Feedback.id).label('count')
    ).join(
        Feedback, Category.id == Feedback.category_id
    ).filter(
        Feedback.tenant_id == tenant.id
    ).group_by(Category.name).all()
    
    categories_breakdown = {cat.name: cat.count for cat in categories_data}
    
    # Sentiment distribution
    sentiment_ranges = [
        ("Very Negative", -1.0, -0.6),
        ("Negative", -0.6, -0.2),
        ("Neutral", -0.2, 0.2),
        ("Positive", 0.2, 0.6),
        ("Very Positive", 0.6, 1.0)
    ]
    
    sentiment_distribution = {}
    for label, min_val, max_val in sentiment_ranges:
        count = db.query(func.count(Feedback.id)).filter(
            Feedback.tenant_id == tenant.id,
            Feedback.sentiment_score >= min_val,
            Feedback.sentiment_score < max_val
        ).scalar()
        sentiment_distribution[label] = count
    
    # Recent clusters
    recent_clusters = db.query(FeedbackCluster).filter(
        FeedbackCluster.tenant_id == tenant.id
    ).order_by(FeedbackCluster.created_at.desc()).limit(5).all()
    
    clusters_data = []
    for cluster in recent_clusters:
        clusters_data.append({
            "id": cluster.id,
            "name": cluster.name,
            "description": cluster.description,
            "size": cluster.size,
            "avg_sentiment": cluster.avg_sentiment,
            "priority_score": cluster.priority_score
        })
    
    return FeedbackAnalytics(
        total_feedback=total_feedback or 0,
        processed_feedback=processed_feedback or 0,
        categories_breakdown=categories_breakdown,
        sentiment_distribution=sentiment_distribution,
        recent_clusters=clusters_data
    )

@router.get("/trends")
async def get_feedback_trends(
    days: int = 30,
    tenant: Tenant = Depends(get_tenant_by_api_key),
    db: Session = Depends(get_db)
):
    """Get feedback trends over time"""
    
    from datetime import datetime, timedelta
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    # Daily feedback counts
    daily_counts = db.query(
        func.date(Feedback.created_at).label('date'),
        func.count(Feedback.id).label('count')
    ).filter(
        Feedback.tenant_id == tenant.id,
        Feedback.created_at >= start_date
    ).group_by(func.date(Feedback.created_at)).all()
    
    # Convert to dict for easier frontend consumption
    trends_data = {
        str(row.date): row.count for row in daily_counts
    }
    
    return {"trends": trends_data, "period_days": days}

@router.get("/export")
async def export_feedback(
    format: str = "json",  # json, csv
    tenant: Tenant = Depends(get_tenant_by_api_key),
    db: Session = Depends(get_db)
):
    """Export feedback data"""
    
    feedback_items = db.query(Feedback).filter(
        Feedback.tenant_id == tenant.id
    ).all()
    
    if format == "json":
        export_data = []
        for item in feedback_items:
            export_data.append({
                "id": item.id,
                "text": item.text,
                "user_id": item.user_id,
                "user_email": item.user_email,
                "page_url": item.page_url,
                "category": item.category.name if item.category else None,
                "sentiment_score": item.sentiment_score,
                "priority_score": item.priority_score,
                "created_at": item.created_at.isoformat(),
                "metadata": item.metadata
            })
        return {"data": export_data, "format": "json"}
    
    elif format == "csv":
        # For CSV, you'd typically use pandas or csv module
        # This is a simplified version
        csv_data = "id,text,user_id,category,sentiment_score,created_at\n"
        for item in feedback_items:
            csv_data += f"{item.id},\"{item.text}\",{item.user_id or ''},"
            csv_data += f"{item.category.name if item.category else ''},"
            csv_data += f"{item.sentiment_score or ''},\"{item.created_at}\"\n"
        
        return {"data": csv_data, "format": "csv"}
    
    else:
        raise HTTPException(status_code=400, detail="Unsupported export format")