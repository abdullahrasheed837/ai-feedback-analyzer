export interface Feedback {
  id: number
  text: string
  user_id?: string
  user_email?: string
  page_url?: string
  category?: string
  sentiment_score?: number
  priority_score?: number
  is_processed: boolean
  created_at: string
}

export interface FeedbackAnalytics {
  total_feedback: number
  processed_feedback: number
  categories_breakdown: Record<string, number>
  sentiment_distribution: Record<string, number>
  recent_clusters: ClusterData[]
}

export interface ClusterData {
  id: number
  name: string
  description: string
  size: number
  avg_sentiment: number
  priority_score: number
}

export interface Tenant {
  id: number
  name: string
  domain: string
  api_key: string
  plan: string
  is_active: boolean
  created_at: string
}

export interface Category {
  id: number
  name: string
  description?: string
  color: string
  keywords: string[]
}

export interface Integration {
  id: number
  type: string
  name: string
  is_active: boolean
}