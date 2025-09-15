from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, JSON, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import uuid

class Tenant(Base):
    __tablename__ = "tenants"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    domain = Column(String(255), unique=True, index=True)
    api_key = Column(String(255), unique=True, index=True)
    plan = Column(String(50), default="free")  # free, pro, enterprise
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Configuration for integrations
    config = Column(JSON, default={})  # Slack, Jira, Notion tokens/settings
    
    # Relationships
    feedback_items = relationship("Feedback", back_populates="tenant")
    categories = relationship("Category", back_populates="tenant")

class Feedback(Base):
    __tablename__ = "feedback"
    
    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False)
    
    # Original feedback data
    text = Column(Text, nullable=False)
    user_id = Column(String(255))  # Optional user identifier from client
    user_email = Column(String(255))
    page_url = Column(String(500))
    user_agent = Column(String(500))
    metadata = Column(JSON, default={})  # Additional context from widget
    
    # AI processing results
    category_id = Column(Integer, ForeignKey("categories.id"))
    sentiment_score = Column(Float)  # -1 to 1 (negative to positive)
    priority_score = Column(Float)  # 0 to 1 (low to high priority)
    embedding = Column(JSON)  # Vector embedding for clustering
    
    # Processing status
    is_processed = Column(Boolean, default=False)
    is_reviewed = Column(Boolean, default=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    processed_at = Column(DateTime(timezone=True))
    
    # Relationships
    tenant = relationship("Tenant", back_populates="feedback_items")
    category = relationship("Category", back_populates="feedback_items")

class Category(Base):
    __tablename__ = "categories"
    
    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False)
    
    name = Column(String(100), nullable=False)  # bug, feature_request, praise, complaint
    description = Column(Text)
    color = Column(String(7), default="#3B82F6")  # Hex color for UI
    
    # Auto-categorization settings
    keywords = Column(JSON, default=[])  # Keywords that trigger this category
    ai_prompt = Column(Text)  # Custom prompt for AI categorization
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    tenant = relationship("Tenant", back_populates="categories")
    feedback_items = relationship("Feedback", back_populates="category")

class FeedbackCluster(Base):
    __tablename__ = "feedback_clusters"
    
    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False)
    
    name = Column(String(255))  # AI-generated cluster name
    description = Column(Text)  # Summary of cluster
    feedback_ids = Column(JSON, default=[])  # List of feedback IDs in cluster
    
    # Cluster metrics
    size = Column(Integer, default=0)
    avg_sentiment = Column(Float)
    priority_score = Column(Float)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class Integration(Base):
    __tablename__ = "integrations"
    
    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False)
    
    type = Column(String(50), nullable=False)  # slack, jira, notion, trello
    name = Column(String(255))
    config = Column(JSON, default={})  # Integration-specific settings
    webhook_url = Column(String(500))
    
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())