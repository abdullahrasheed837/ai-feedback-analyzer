from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.database import Tenant, Integration
from app.services.webhook_service import send_to_n8n
import httpx
import json

router = APIRouter()

@router.post("/n8n/feedback-processed")
async def feedback_processed_webhook(
    feedback_data: dict,
    request: Request,
    db: Session = Depends(get_db)
):
    """Webhook endpoint called when feedback is processed by AI"""
    
    feedback_id = feedback_data.get("feedback_id")
    tenant_id = feedback_data.get("tenant_id")
    
    if not feedback_id or not tenant_id:
        raise HTTPException(status_code=400, detail="Missing required fields")
    
    # Get tenant
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant not found")
    
    # Send to n8n for workflow processing
    await send_to_n8n(feedback_data, tenant.config)
    
    return {"status": "webhook_processed"}

@router.post("/slack/command")
async def slack_slash_command(
    request: Request,
    db: Session = Depends(get_db)
):
    """Handle Slack slash commands for feedback insights"""
    
    form_data = await request.form()
    
    command = form_data.get("command")
    text = form_data.get("text", "")
    team_id = form_data.get("team_id")
    
    # Find tenant by Slack team ID (stored in config)
    tenant = db.query(Tenant).filter(
        Tenant.config.contains({"slack_team_id": team_id})
    ).first()
    
    if not tenant:
        return {"text": "This workspace is not connected to AI Feedback Analyzer"}
    
    if command == "/feedback-summary":
        # Get recent feedback summary
        from app.api.analytics import get_analytics_dashboard
        
        try:
            analytics = await get_analytics_dashboard(tenant, db)
            
            response_text = f"""
📊 *Feedback Summary*
• Total Feedback: {analytics.total_feedback}
• Processed: {analytics.processed_feedback}
• Categories: {', '.join([f"{k}: {v}" for k, v in analytics.categories_breakdown.items()])}
• Recent Sentiment: {analytics.sentiment_distribution}
            """
            
            return {"text": response_text}
        except Exception as e:
            return {"text": f"Error getting summary: {str(e)}"}
    
    return {"text": "Unknown command"}

@router.post("/github/webhook")
async def github_webhook(
    request: Request,
    db: Session = Depends(get_db)
):
    """Handle GitHub webhooks for issue creation"""
    
    payload = await request.json()
    event_type = request.headers.get("X-GitHub-Event")
    
    if event_type == "issues" and payload.get("action") == "opened":
        # When a new issue is created, check if it should be linked to feedback
        issue_body = payload.get("issue", {}).get("body", "")
        
        # Look for feedback ID in issue body
        if "Feedback ID:" in issue_body:
            # Extract feedback ID and update the feedback record
            # This would link GitHub issues back to original feedback
            pass
    
    return {"status": "webhook_received"}

@router.get("/integrations/{tenant_id}")
async def get_integrations(
    tenant_id: int,
    db: Session = Depends(get_db)
):
    """Get available integrations for a tenant"""
    
    integrations = db.query(Integration).filter(
        Integration.tenant_id == tenant_id,
        Integration.is_active == True
    ).all()
    
    return {
        "integrations": [
            {
                "id": integration.id,
                "type": integration.type,
                "name": integration.name,
                "is_active": integration.is_active
            }
            for integration in integrations
        ]
    }