from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime

# Feedback schemas
class FeedbackCreate(BaseModel):
    text: str
    user_id: Optional[str] = None
    user_email: Optional[EmailStr] = None
    page_url: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = {}

class FeedbackResponse(BaseModel):
    id: int
    text: str
    user_id: Optional[str]
    user_email: Optional[str]
    page_url: Optional[str]
    category: Optional[str]
    sentiment_score: Optional[float]
    priority_score: Optional[float]
    is_processed: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Tenant schemas
class TenantCreate(BaseModel):
    name: str
    domain: str
    plan: str = "free"

class TenantResponse(BaseModel):
    id: int
    name: str
    domain: str
    api_key: str
    plan: str
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Category schemas
class CategoryCreate(BaseModel):
    name: str
    description: Optional[str] = None
    color: str = "#3B82F6"
    keywords: List[str] = []

class CategoryResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    color: str
    keywords: List[str]
    
    class Config:
        from_attributes = True

# Analytics schemas
class FeedbackAnalytics(BaseModel):
    total_feedback: int
    processed_feedback: int
    categories_breakdown: Dict[str, int]
    sentiment_distribution: Dict[str, int]
    recent_clusters: List[Dict[str, Any]]

# Widget configuration schema
class WidgetConfig(BaseModel):
    api_key: str
    theme: Dict[str, str] = {
        "primary_color": "#3B82F6",
        "text_color": "#1F2937",
        "background_color": "#FFFFFF"
    }
    position: str = "bottom-right"  # bottom-right, bottom-left, etc.
    collect_email: bool = False
    collect_metadata: bool = True
    custom_fields: List[Dict[str, str]] = []