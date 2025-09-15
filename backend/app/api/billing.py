from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from typing import Dict, Any
import stripe
from app.core.config import settings
from app.core.database import get_db
from app.models.database import Tenant
from app.api.auth import get_current_tenant
from datetime import datetime, timedelta

router = APIRouter()

# Initialize Stripe
stripe.api_key = settings.STRIPE_SECRET_KEY

PRICING_PLANS = {
    "free": {
        "name": "Free",
        "price": 0,
        "feedback_limit": 100,
        "features": ["Basic analytics", "Email support", "Widget customization"]
    },
    "pro": {
        "name": "Pro",
        "price": 29,
        "stripe_price_id": "price_pro_monthly",
        "feedback_limit": 5000,
        "features": [
            "Advanced analytics", 
            "AI clustering", 
            "Slack integration",
            "Jira integration", 
            "Priority support"
        ]
    },
    "enterprise": {
        "name": "Enterprise",
        "price": 99,
        "stripe_price_id": "price_enterprise_monthly",
        "feedback_limit": 50000,
        "features": [
            "Unlimited feedback",
            "Custom integrations",
            "White-label widget",
            "Dedicated support",
            "Custom AI models",
            "SLA guarantee"
        ]
    }
}

@router.get("/plans")
async def get_pricing_plans():
    """Get available pricing plans"""
    return {"plans": PRICING_PLANS}

@router.post("/create-checkout-session")
async def create_checkout_session(
    plan: str,
    tenant: Tenant = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    """Create Stripe checkout session for plan upgrade"""
    
    if plan not in PRICING_PLANS:
        raise HTTPException(status_code=400, detail="Invalid plan")
    
    plan_data = PRICING_PLANS[plan]
    
    if plan == "free":
        raise HTTPException(status_code=400, detail="Cannot checkout for free plan")
    
    try:
        # Create checkout session
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[
                {
                    'price': plan_data["stripe_price_id"],
                    'quantity': 1,
                }
            ],
            mode='subscription',
            customer_email=tenant.config.get("contact_email"),
            metadata={
                'tenant_id': str(tenant.id),
                'plan': plan
            },
            success_url=f"{settings.FRONTEND_URL}/billing/success?session_id={{CHECKOUT_SESSION_ID}}",
            cancel_url=f"{settings.FRONTEND_URL}/billing/cancel",
            allow_promotion_codes=True,
            subscription_data={
                'metadata': {
                    'tenant_id': str(tenant.id),
                    'plan': plan
                }
            }
        )
        
        return {"checkout_url": checkout_session.url}
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error creating checkout session: {str(e)}")

@router.post("/create-portal-session")
async def create_portal_session(
    tenant: Tenant = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    """Create Stripe customer portal session"""
    
    customer_id = tenant.config.get("stripe_customer_id")
    
    if not customer_id:
        raise HTTPException(status_code=400, detail="No Stripe customer found")
    
    try:
        portal_session = stripe.billing_portal.Session.create(
            customer=customer_id,
            return_url=f"{settings.FRONTEND_URL}/billing"
        )
        
        return {"portal_url": portal_session.url}
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error creating portal session: {str(e)}")

@router.get("/subscription")
async def get_subscription_info(
    tenant: Tenant = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    """Get current subscription information"""
    
    customer_id = tenant.config.get("stripe_customer_id")
    
    if not customer_id:
        return {
            "plan": "free",
            "status": "active",
            "feedback_usage": 0,
            "feedback_limit": PRICING_PLANS["free"]["feedback_limit"]
        }
    
    try:
        # Get customer subscriptions
        subscriptions = stripe.Subscription.list(
            customer=customer_id,
            status='active',
            limit=1
        )
        
        if not subscriptions.data:
            return {
                "plan": "free",
                "status": "active",
                "feedback_usage": 0,
                "feedback_limit": PRICING_PLANS["free"]["feedback_limit"]
            }
        
        subscription = subscriptions.data[0]
        plan = subscription.metadata.get("plan", "free")
        
        # Calculate usage (feedback count for current month)
        from app.models.database import Feedback
        from sqlalchemy import func
        
        current_month_start = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        feedback_usage = db.query(func.count(Feedback.id)).filter(
            Feedback.tenant_id == tenant.id,
            Feedback.created_at >= current_month_start
        ).scalar() or 0
        
        return {
            "plan": plan,
            "status": subscription.status,
            "current_period_start": subscription.current_period_start,
            "current_period_end": subscription.current_period_end,
            "feedback_usage": feedback_usage,
            "feedback_limit": PRICING_PLANS[plan]["feedback_limit"],
            "subscription_id": subscription.id
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving subscription: {str(e)}")

@router.get("/usage")
async def get_usage_stats(
    tenant: Tenant = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    """Get detailed usage statistics"""
    
    from app.models.database import Feedback
    from sqlalchemy import func
    
    # Current month usage
    current_month_start = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    current_month_usage = db.query(func.count(Feedback.id)).filter(
        Feedback.tenant_id == tenant.id,
        Feedback.created_at >= current_month_start
    ).scalar() or 0
    
    # Previous month usage
    prev_month_start = (current_month_start - timedelta(days=1)).replace(day=1)
    prev_month_usage = db.query(func.count(Feedback.id)).filter(
        Feedback.tenant_id == tenant.id,
        Feedback.created_at >= prev_month_start,
        Feedback.created_at < current_month_start
    ).scalar() or 0
    
    # Daily usage for current month
    daily_usage = db.query(
        func.date(Feedback.created_at).label('date'),
        func.count(Feedback.id).label('count')
    ).filter(
        Feedback.tenant_id == tenant.id,
        Feedback.created_at >= current_month_start
    ).group_by(func.date(Feedback.created_at)).all()
    
    current_plan = tenant.plan
    plan_limit = PRICING_PLANS[current_plan]["feedback_limit"]
    
    return {
        "current_month": {
            "usage": current_month_usage,
            "limit": plan_limit,
            "percentage": (current_month_usage / plan_limit * 100) if plan_limit > 0 else 0
        },
        "previous_month": {
            "usage": prev_month_usage
        },
        "daily_breakdown": [
            {
                "date": str(row.date),
                "count": row.count
            }
            for row in daily_usage
        ],
        "plan": current_plan
    }

@router.post("/webhook")
async def stripe_webhook(
    request: Request,
    db: Session = Depends(get_db)
):
    """Handle Stripe webhooks"""
    
    payload = await request.body()
    sig_header = request.headers.get('stripe-signature')
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
        )
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid payload")
    except stripe.error.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Invalid signature")
    
    # Handle the event
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        await handle_checkout_completed(session, db)
        
    elif event['type'] == 'customer.subscription.updated':
        subscription = event['data']['object']
        await handle_subscription_updated(subscription, db)
        
    elif event['type'] == 'customer.subscription.deleted':
        subscription = event['data']['object']
        await handle_subscription_cancelled(subscription, db)
        
    elif event['type'] == 'invoice.payment_failed':
        invoice = event['data']['object']
        await handle_payment_failed(invoice, db)
    
    return {"status": "success"}

async def handle_checkout_completed(session: Dict[str, Any], db: Session):
    """Handle successful checkout"""
    
    tenant_id = int(session['metadata']['tenant_id'])
    plan = session['metadata']['plan']
    
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    if not tenant:
        return
    
    # Update tenant plan
    tenant.plan = plan
    
    # Update tenant config with Stripe customer ID
    if not tenant.config:
        tenant.config = {}
    tenant.config['stripe_customer_id'] = session['customer']
    
    db.commit()
    
    print(f"Tenant {tenant_id} upgraded to {plan}")

async def handle_subscription_updated(subscription: Dict[str, Any], db: Session):
    """Handle subscription updates"""
    
    tenant_id = subscription['metadata'].get('tenant_id')
    if not tenant_id:
        return
    
    tenant = db.query(Tenant).filter(Tenant.id == int(tenant_id)).first()
    if not tenant:
        return
    
    # Update subscription status
    if subscription['status'] == 'active':
        plan = subscription['metadata'].get('plan', 'free')
        tenant.plan = plan
    elif subscription['status'] in ['canceled', 'unpaid']:
        tenant.plan = 'free'
    
    db.commit()

async def handle_subscription_cancelled(subscription: Dict[str, Any], db: Session):
    """Handle subscription cancellation"""
    
    tenant_id = subscription['metadata'].get('tenant_id')
    if not tenant_id:
        return
    
    tenant = db.query(Tenant).filter(Tenant.id == int(tenant_id)).first()
    if not tenant:
        return
    
    # Downgrade to free plan
    tenant.plan = 'free'
    db.commit()
    
    print(f"Tenant {tenant_id} downgraded to free plan")

async def handle_payment_failed(invoice: Dict[str, Any], db: Session):
    """Handle failed payments"""
    
    customer_id = invoice['customer']
    
    # Find tenant by customer ID
    tenant = db.query(Tenant).filter(
        Tenant.config.contains({"stripe_customer_id": customer_id})
    ).first()
    
    if not tenant:
        return
    
    # You might want to send a notification here
    print(f"Payment failed for tenant {tenant.id}")

@router.post("/usage-alert")
async def check_usage_limits(
    tenant: Tenant = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    """Check if tenant is approaching usage limits"""
    
    from app.models.database import Feedback
    from sqlalchemy import func
    
    current_month_start = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    current_usage = db.query(func.count(Feedback.id)).filter(
        Feedback.tenant_id == tenant.id,
        Feedback.created_at >= current_month_start
    ).scalar() or 0
    
    plan_limit = PRICING_PLANS[tenant.plan]["feedback_limit"]
    usage_percentage = (current_usage / plan_limit) * 100 if plan_limit > 0 else 0
    
    alerts = []
    
    if usage_percentage >= 90:
        alerts.append({
            "level": "critical",
            "message": f"You've used {usage_percentage:.1f}% of your monthly feedback limit"
        })
    elif usage_percentage >= 75:
        alerts.append({
            "level": "warning", 
            "message": f"You've used {usage_percentage:.1f}% of your monthly feedback limit"
        })
    
    return {
        "usage_percentage": usage_percentage,
        "current_usage": current_usage,
        "limit": plan_limit,
        "alerts": alerts
    }