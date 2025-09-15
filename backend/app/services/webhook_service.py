import httpx
import json
from typing import Dict, Any
from app.core.config import settings

async def send_to_n8n(data: Dict[str, Any], tenant_config: Dict[str, Any] = None):
    """
    Send data to n8n webhook for workflow processing
    """
    try:
        if not settings.N8N_WEBHOOK_URL:
            print("N8N webhook URL not configured")
            return False
        
        # Prepare webhook payload
        payload = {
            "event": "feedback_processed",
            "data": data,
            "tenant_config": tenant_config or {},
            "timestamp": data.get("timestamp")
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                settings.N8N_WEBHOOK_URL,
                json=payload,
                timeout=30.0
            )
            
            if response.status_code == 200:
                print(f"Successfully sent data to n8n: {data.get('feedback_id')}")
                return True
            else:
                print(f"n8n webhook failed: {response.status_code}")
                return False
                
    except Exception as e:
        print(f"Error sending to n8n: {e}")
        return False

async def send_slack_notification(webhook_url: str, message: str, channel: str = None):
    """
    Send notification to Slack
    """
    try:
        payload = {
            "text": message,
            "username": "AI Feedback Bot",
            "icon_emoji": ":robot_face:"
        }
        
        if channel:
            payload["channel"] = channel
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                webhook_url,
                json=payload,
                timeout=10.0
            )
            
            return response.status_code == 200
            
    except Exception as e:
        print(f"Error sending Slack notification: {e}")
        return False

async def create_jira_ticket(jira_config: Dict[str, Any], feedback_data: Dict[str, Any]):
    """
    Create a Jira ticket from feedback
    """
    try:
        # Extract Jira configuration
        jira_url = jira_config.get("url")
        username = jira_config.get("username")
        api_token = jira_config.get("api_token")
        project_key = jira_config.get("project_key")
        
        if not all([jira_url, username, api_token, project_key]):
            print("Incomplete Jira configuration")
            return False
        
        # Prepare ticket data
        ticket_data = {
            "fields": {
                "project": {"key": project_key},
                "summary": f"Feedback: {feedback_data.get('text', '')[:50]}...",
                "description": {
                    "type": "doc",
                    "version": 1,
                    "content": [
                        {
                            "type": "paragraph",
                            "content": [
                                {
                                    "type": "text",
                                    "text": f"User Feedback: {feedback_data.get('text', '')}"
                                }
                            ]
                        },
                        {
                            "type": "paragraph",
                            "content": [
                                {
                                    "type": "text",
                                    "text": f"Category: {feedback_data.get('category', 'Unknown')}"
                                }
                            ]
                        },
                        {
                            "type": "paragraph",
                            "content": [
                                {
                                    "type": "text",
                                    "text": f"Sentiment: {feedback_data.get('sentiment_score', 'Unknown')}"
                                }
                            ]
                        },
                        {
                            "type": "paragraph",
                            "content": [
                                {
                                    "type": "text",
                                    "text": f"Page URL: {feedback_data.get('page_url', 'Unknown')}"
                                }
                            ]
                        },
                        {
                            "type": "paragraph",
                            "content": [
                                {
                                    "type": "text",
                                    "text": f"Feedback ID: {feedback_data.get('feedback_id')}"
                                }
                            ]
                        }
                    ]
                },
                "issuetype": {"name": "Task"}
            }
        }
        
        # Determine issue type based on category
        category = feedback_data.get('category', '').lower()
        if category == 'bug':
            ticket_data["fields"]["issuetype"]["name"] = "Bug"
        elif category == 'feature_request':
            ticket_data["fields"]["issuetype"]["name"] = "Story"
        
        # Set priority based on priority score
        priority_score = feedback_data.get('priority_score', 0.5)
        if priority_score > 0.8:
            ticket_data["fields"]["priority"] = {"name": "High"}
        elif priority_score > 0.6:
            ticket_data["fields"]["priority"] = {"name": "Medium"}
        else:
            ticket_data["fields"]["priority"] = {"name": "Low"}
        
        # Create the ticket
        auth = (username, api_token)
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{jira_url}/rest/api/3/issue",
                json=ticket_data,
                auth=auth,
                timeout=30.0
            )
            
            if response.status_code == 201:
                ticket_key = response.json().get("key")
                print(f"Created Jira ticket: {ticket_key}")
                return ticket_key
            else:
                print(f"Failed to create Jira ticket: {response.status_code}")
                return False
                
    except Exception as e:
        print(f"Error creating Jira ticket: {e}")
        return False

async def update_notion_database(notion_config: Dict[str, Any], feedback_data: Dict[str, Any]):
    """
    Add feedback data to Notion database
    """
    try:
        notion_token = notion_config.get("token")
        database_id = notion_config.get("database_id")
        
        if not notion_token or not database_id:
            print("Incomplete Notion configuration")
            return False
        
        # Prepare Notion page data
        page_data = {
            "parent": {"database_id": database_id},
            "properties": {
                "Feedback": {
                    "title": [
                        {
                            "text": {
                                "content": feedback_data.get('text', '')[:100] + "..."
                            }
                        }
                    ]
                },
                "Category": {
                    "select": {
                        "name": feedback_data.get('category', 'Other').title()
                    }
                },
                "Sentiment": {
                    "number": feedback_data.get('sentiment_score')
                },
                "Priority": {
                    "number": feedback_data.get('priority_score')
                },
                "Page URL": {
                    "url": feedback_data.get('page_url')
                },
                "Created": {
                    "date": {
                        "start": feedback_data.get('created_at')
                    }
                }
            }
        }
        
        # Add full feedback text to page content
        if feedback_data.get('text'):
            page_data["children"] = [
                {
                    "object": "block",
                    "type": "paragraph",
                    "paragraph": {
                        "rich_text": [
                            {
                                "type": "text",
                                "text": {
                                    "content": feedback_data.get('text', '')
                                }
                            }
                        ]
                    }
                }
            ]
        
        headers = {
            "Authorization": f"Bearer {notion_token}",
            "Content-Type": "application/json",
            "Notion-Version": "2022-06-28"
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.notion.com/v1/pages",
                json=page_data,
                headers=headers,
                timeout=30.0
            )
            
            if response.status_code == 200:
                page_id = response.json().get("id")
                print(f"Created Notion page: {page_id}")
                return page_id
            else:
                print(f"Failed to create Notion page: {response.status_code}")
                return False
                
    except Exception as e:
        print(f"Error updating Notion: {e}")
        return False

# Weekly report generation functions
async def generate_weekly_report(tenant_id: int):
    """
    Generate weekly feedback report
    """
    from datetime import datetime, timedelta
    from app.core.database import SessionLocal
    from app.models.database import Feedback, Category
    from sqlalchemy import func
    
    db = SessionLocal()
    try:
        # Get feedback from last week
        week_ago = datetime.utcnow() - timedelta(days=7)
        
        feedback_count = db.query(func.count(Feedback.id)).filter(
            Feedback.tenant_id == tenant_id,
            Feedback.created_at >= week_ago
        ).scalar()
        
        # Category breakdown
        categories = db.query(
            Category.name,
            func.count(Feedback.id).label('count')
        ).join(
            Feedback, Category.id == Feedback.category_id
        ).filter(
            Feedback.tenant_id == tenant_id,
            Feedback.created_at >= week_ago
        ).group_by(Category.name).all()
        
        # Average sentiment
        avg_sentiment = db.query(func.avg(Feedback.sentiment_score)).filter(
            Feedback.tenant_id == tenant_id,
            Feedback.created_at >= week_ago,
            Feedback.sentiment_score.isnot(None)
        ).scalar()
        
        # Top priority items
        high_priority = db.query(Feedback).filter(
            Feedback.tenant_id == tenant_id,
            Feedback.created_at >= week_ago,
            Feedback.priority_score > 0.7
        ).order_by(Feedback.priority_score.desc()).limit(5).all()
        
        # Generate report
        report = {
            "period": "Last 7 days",
            "total_feedback": feedback_count or 0,
            "categories": {cat.name: cat.count for cat in categories},
            "average_sentiment": round(avg_sentiment or 0, 2),
            "high_priority_items": [
                {
                    "text": item.text[:100] + "...",
                    "category": item.category.name if item.category else "Unknown",
                    "priority": item.priority_score,
                    "page_url": item.page_url
                }
                for item in high_priority
            ]
        }
        
        return report
        
    finally:
        db.close()