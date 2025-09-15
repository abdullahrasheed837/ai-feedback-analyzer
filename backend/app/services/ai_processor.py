import openai
from typing import Dict, List, Optional, Tuple
from sqlalchemy.orm import Session
from app.models.database import Feedback, Category, FeedbackCluster, Tenant
from app.core.config import settings
from app.core.database import SessionLocal
import json
import numpy as np
from datetime import datetime
from celery import Celery

# Initialize Celery
celery_app = Celery('ai_processor', broker=settings.REDIS_URL)

# Initialize OpenAI
openai.api_key = settings.OPENAI_API_KEY

class AIFeedbackProcessor:
    def __init__(self):
        self.categories = {
            "bug": "Software bugs, errors, or technical issues",
            "feature_request": "Requests for new features or functionality",
            "praise": "Positive feedback, compliments, or appreciation",
            "complaint": "Negative feedback, dissatisfaction, or problems",
            "suggestion": "General suggestions or improvements",
            "question": "Questions or requests for clarification",
            "other": "Feedback that doesn't fit other categories"
        }
    
    def categorize_feedback(self, text: str) -> Tuple[str, float]:
        """
        Categorize feedback using OpenAI GPT
        Returns: (category, confidence_score)
        """
        try:
            prompt = f"""
            Analyze the following user feedback and categorize it into one of these categories:
            
            Categories:
            - bug: Software bugs, errors, or technical issues
            - feature_request: Requests for new features or functionality  
            - praise: Positive feedback, compliments, or appreciation
            - complaint: Negative feedback, dissatisfaction, or problems
            - suggestion: General suggestions or improvements
            - question: Questions or requests for clarification
            - other: Feedback that doesn't fit other categories
            
            Feedback: "{text}"
            
            Respond with only the category name and confidence score (0-1) in this format:
            category: [category_name]
            confidence: [score]
            """
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=50,
                temperature=0.1
            )
            
            result = response.choices[0].message.content.strip()
            
            # Parse response
            lines = result.split('\n')
            category = "other"
            confidence = 0.5
            
            for line in lines:
                if line.startswith("category:"):
                    category = line.split(":")[1].strip()
                elif line.startswith("confidence:"):
                    confidence = float(line.split(":")[1].strip())
            
            return category, confidence
            
        except Exception as e:
            print(f"Error categorizing feedback: {e}")
            return "other", 0.5
    
    def analyze_sentiment(self, text: str) -> float:
        """
        Analyze sentiment using OpenAI
        Returns: sentiment score from -1 (very negative) to 1 (very positive)
        """
        try:
            prompt = f"""
            Analyze the sentiment of this feedback and rate it on a scale from -1 to 1:
            -1 = Very negative
            0 = Neutral
            1 = Very positive
            
            Feedback: "{text}"
            
            Respond with only the numerical score (e.g., 0.7 or -0.3):
            """
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=10,
                temperature=0.1
            )
            
            score = float(response.choices[0].message.content.strip())
            return max(-1, min(1, score))  # Clamp between -1 and 1
            
        except Exception as e:
            print(f"Error analyzing sentiment: {e}")
            return 0.0
    
    def calculate_priority(self, text: str, sentiment: float, category: str) -> float:
        """
        Calculate priority score based on multiple factors
        Returns: priority score from 0 (low) to 1 (high)
        """
        priority = 0.5  # Base priority
        
        # Sentiment impact
        if sentiment < -0.5:
            priority += 0.3  # Negative feedback gets higher priority
        elif sentiment > 0.5:
            priority += 0.1  # Positive feedback gets slight priority
        
        # Category impact
        category_weights = {
            "bug": 0.4,
            "complaint": 0.3,
            "feature_request": 0.2,
            "question": 0.1,
            "praise": -0.1,
            "suggestion": 0.1,
            "other": 0.0
        }
        priority += category_weights.get(category, 0)
        
        # Text analysis for urgency keywords
        urgency_keywords = [
            "urgent", "critical", "broken", "error", "crash", "bug",
            "immediately", "asap", "important", "serious", "major"
        ]
        
        text_lower = text.lower()
        urgency_count = sum(1 for keyword in urgency_keywords if keyword in text_lower)
        priority += min(0.3, urgency_count * 0.1)
        
        # Text length impact (longer feedback might be more detailed/important)
        if len(text) > 200:
            priority += 0.1
        
        return max(0, min(1, priority))  # Clamp between 0 and 1
    
    def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for feedback clustering
        """
        try:
            response = openai.Embedding.create(
                model="text-embedding-ada-002",
                input=text
            )
            return response['data'][0]['embedding']
        except Exception as e:
            print(f"Error generating embedding: {e}")
            return [0.0] * 1536  # Return zero vector on error
    
    def process_feedback(self, feedback_id: int) -> bool:
        """
        Process a single feedback item with AI analysis
        """
        db = SessionLocal()
        try:
            feedback = db.query(Feedback).filter(Feedback.id == feedback_id).first()
            if not feedback:
                return False
            
            # Skip if already processed
            if feedback.is_processed:
                return True
            
            # AI Analysis
            category_name, confidence = self.categorize_feedback(feedback.text)
            sentiment_score = self.analyze_sentiment(feedback.text)
            priority_score = self.calculate_priority(feedback.text, sentiment_score, category_name)
            embedding = self.generate_embedding(feedback.text)
            
            # Get or create category
            category = db.query(Category).filter(
                Category.tenant_id == feedback.tenant_id,
                Category.name == category_name
            ).first()
            
            if not category:
                category = Category(
                    tenant_id=feedback.tenant_id,
                    name=category_name,
                    description=self.categories.get(category_name, "")
                )
                db.add(category)
                db.commit()
                db.refresh(category)
            
            # Update feedback with AI results
            feedback.category_id = category.id
            feedback.sentiment_score = sentiment_score
            feedback.priority_score = priority_score
            feedback.embedding = embedding
            feedback.is_processed = True
            feedback.processed_at = datetime.utcnow()
            
            db.commit()
            
            # Trigger clustering and webhook
            self.trigger_clustering(feedback.tenant_id, db)
            self.trigger_webhook(feedback_id, feedback.tenant_id)
            
            return True
            
        except Exception as e:
            print(f"Error processing feedback {feedback_id}: {e}")
            db.rollback()
            return False
        finally:
            db.close()
    
    def trigger_clustering(self, tenant_id: int, db: Session):
        """
        Trigger clustering analysis for similar feedback
        """
        try:
            # Get recent unprocessed feedback for clustering
            recent_feedback = db.query(Feedback).filter(
                Feedback.tenant_id == tenant_id,
                Feedback.is_processed == True,
                Feedback.embedding.isnot(None)
            ).order_by(Feedback.created_at.desc()).limit(100).all()
            
            if len(recent_feedback) < 3:
                return  # Need at least 3 items for clustering
            
            # Simple clustering based on embedding similarity
            # In production, you'd use more sophisticated clustering algorithms
            embeddings = [item.embedding for item in recent_feedback]
            
            # Find similar feedback (simple cosine similarity)
            clusters = self.simple_clustering(recent_feedback, embeddings)
            
            # Update or create clusters
            for cluster_data in clusters:
                if len(cluster_data['feedback_ids']) >= 2:  # At least 2 items
                    cluster_name = self.generate_cluster_name(cluster_data['texts'])
                    
                    cluster = FeedbackCluster(
                        tenant_id=tenant_id,
                        name=cluster_name,
                        description=self.generate_cluster_description(cluster_data['texts']),
                        feedback_ids=cluster_data['feedback_ids'],
                        size=len(cluster_data['feedback_ids']),
                        avg_sentiment=sum(cluster_data['sentiments']) / len(cluster_data['sentiments']),
                        priority_score=max(cluster_data['priorities'])
                    )
                    db.add(cluster)
            
            db.commit()
            
        except Exception as e:
            print(f"Error clustering feedback: {e}")
    
    def simple_clustering(self, feedback_items: List[Feedback], embeddings: List[List[float]]) -> List[Dict]:
        """
        Simple clustering algorithm based on cosine similarity
        """
        clusters = []
        used_indices = set()
        
        for i, item1 in enumerate(feedback_items):
            if i in used_indices:
                continue
                
            cluster = {
                'feedback_ids': [item1.id],
                'texts': [item1.text],
                'sentiments': [item1.sentiment_score or 0],
                'priorities': [item1.priority_score or 0]
            }
            used_indices.add(i)
            
            # Find similar items
            for j, item2 in enumerate(feedback_items):
                if j <= i or j in used_indices:
                    continue
                    
                similarity = self.cosine_similarity(embeddings[i], embeddings[j])
                if similarity > 0.8:  # High similarity threshold
                    cluster['feedback_ids'].append(item2.id)
                    cluster['texts'].append(item2.text)
                    cluster['sentiments'].append(item2.sentiment_score or 0)
                    cluster['priorities'].append(item2.priority_score or 0)
                    used_indices.add(j)
            
            clusters.append(cluster)
        
        return clusters
    
    def cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors"""
        try:
            vec1 = np.array(vec1)
            vec2 = np.array(vec2)
            return np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))
        except:
            return 0.0
    
    def generate_cluster_name(self, texts: List[str]) -> str:
        """Generate a name for a cluster of feedback"""
        try:
            combined_text = " | ".join(texts[:3])  # Use first 3 texts
            
            prompt = f"""
            Generate a short, descriptive name (3-5 words) for this cluster of similar feedback:
            
            {combined_text}
            
            The name should capture the main theme. Examples:
            - "Login Button Issues"
            - "Mobile App Performance"
            - "Feature Request: Dark Mode"
            
            Respond with only the name:
            """
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=20,
                temperature=0.3
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            print(f"Error generating cluster name: {e}")
            return "Feedback Cluster"
    
    def generate_cluster_description(self, texts: List[str]) -> str:
        """Generate a description for a cluster of feedback"""
        try:
            combined_text = " | ".join(texts)
            
            prompt = f"""
            Summarize this cluster of similar feedback in 1-2 sentences:
            
            {combined_text}
            
            Focus on the common issues, themes, or requests:
            """
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=100,
                temperature=0.3
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            print(f"Error generating cluster description: {e}")
            return "A cluster of related feedback items"
    
    def trigger_webhook(self, feedback_id: int, tenant_id: int):
        """Trigger n8n webhook for processed feedback"""
        try:
            from app.services.webhook_service import send_to_n8n
            
            webhook_data = {
                "feedback_id": feedback_id,
                "tenant_id": tenant_id,
                "event": "feedback_processed",
                "timestamp": datetime.utcnow().isoformat()
            }
            
            # This would be called asynchronously in production
            # For now, we'll just log it
            print(f"Webhook triggered for feedback {feedback_id}")
            
        except Exception as e:
            print(f"Error triggering webhook: {e}")

# Celery task for async processing
processor = AIFeedbackProcessor()

@celery_app.task
def process_feedback_async(feedback_id: int):
    """Celery task to process feedback asynchronously"""
    return processor.process_feedback(feedback_id)