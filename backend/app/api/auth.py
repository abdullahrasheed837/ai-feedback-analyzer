from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.database import Tenant
from app.models.schemas import TenantCreate, TenantResponse
import secrets
import hashlib

router = APIRouter()
security = HTTPBearer()

def generate_api_key() -> str:
    """Generate a secure API key"""
    return f"afa_{secrets.token_urlsafe(32)}"

@router.post("/register", response_model=TenantResponse)
async def register_tenant(
    tenant_data: TenantCreate,
    db: Session = Depends(get_db)
):
    """Register a new tenant (company)"""
    
    # Check if domain already exists
    existing_tenant = db.query(Tenant).filter(Tenant.domain == tenant_data.domain).first()
    if existing_tenant:
        raise HTTPException(
            status_code=400,
            detail="Domain already registered"
        )
    
    # Create new tenant
    api_key = generate_api_key()
    tenant = Tenant(
        name=tenant_data.name,
        domain=tenant_data.domain,
        api_key=api_key,
        plan=tenant_data.plan
    )
    
    db.add(tenant)
    db.commit()
    db.refresh(tenant)
    
    return TenantResponse(
        id=tenant.id,
        name=tenant.name,
        domain=tenant.domain,
        api_key=tenant.api_key,
        plan=tenant.plan,
        is_active=tenant.is_active,
        created_at=tenant.created_at
    )

@router.get("/me", response_model=TenantResponse)
async def get_current_tenant(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get current tenant information"""
    
    api_key = credentials.credentials
    tenant = db.query(Tenant).filter(Tenant.api_key == api_key).first()
    
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key"
        )
    
    return TenantResponse(
        id=tenant.id,
        name=tenant.name,
        domain=tenant.domain,
        api_key=tenant.api_key,
        plan=tenant.plan,
        is_active=tenant.is_active,
        created_at=tenant.created_at
    )

@router.post("/regenerate-key")
async def regenerate_api_key(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Regenerate API key for tenant"""
    
    api_key = credentials.credentials
    tenant = db.query(Tenant).filter(Tenant.api_key == api_key).first()
    
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key"
        )
    
    # Generate new API key
    new_api_key = generate_api_key()
    tenant.api_key = new_api_key
    
    db.commit()
    
    return {"new_api_key": new_api_key}