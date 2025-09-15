'use client'

import { Feedback } from '../types'

interface RecentFeedbackProps {
  feedback: Feedback[]
}

export default function RecentFeedback({ feedback }: RecentFeedbackProps) {
  const getSentimentEmoji = (score?: number) => {
    if (!score) return '😐'
    if (score > 0.6) return '😄'
    if (score > 0.2) return '🙂'
    if (score > -0.2) return '😐'
    if (score > -0.6) return '🙁'
    return '😡'
  }

  const getPriorityColor = (score?: number) => {
    if (!score) return 'bg-gray-100 text-gray-800'
    if (score > 0.7) return 'bg-red-100 text-red-800'
    if (score > 0.5) return 'bg-yellow-100 text-yellow-800'
    return 'bg-green-100 text-green-800'
  }

  const getPriorityLabel = (score?: number) => {
    if (!score) return 'Unknown'
    if (score > 0.7) return 'High'
    if (score > 0.5) return 'Medium'
    return 'Low'
  }

  const getCategoryColor = (category?: string) => {
    const colors = {
      bug: 'bg-red-100 text-red-800',
      feature_request: 'bg-blue-100 text-blue-800',
      praise: 'bg-green-100 text-green-800',
      complaint: 'bg-orange-100 text-orange-800',
      suggestion: 'bg-purple-100 text-purple-800',
      question: 'bg-indigo-100 text-indigo-800',
      other: 'bg-gray-100 text-gray-800'
    }
    return colors[category as keyof typeof colors] || 'bg-gray-100 text-gray-800'
  }

  if (feedback.length === 0) {
    return (
      <div className="bg-white rounded-lg shadow-sm p-6">
        <h3 className="text-lg font-medium text-gray-900 mb-4">Recent Feedback</h3>
        <div className="text-center py-8 text-gray-500">
          No feedback available yet. Start collecting feedback with your widget!
        </div>
      </div>
    )
  }

  return (
    <div className="bg-white rounded-lg shadow-sm">
      <div className="p-6 border-b border-gray-200">
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-medium text-gray-900">Recent Feedback</h3>
          <span className="text-sm text-gray-500">{feedback.length} items</span>
        </div>
      </div>
      
      <div className="divide-y divide-gray-200">
        {feedback.map((item) => (
          <div key={item.id} className="p-6 hover:bg-gray-50 transition-colors">
            <div className="flex items-start space-x-4">
              <div className="flex-shrink-0">
                <span className="text-2xl">{getSentimentEmoji(item.sentiment_score)}</span>
              </div>
              
              <div className="flex-1 min-w-0">
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center space-x-2">
                    {item.category && (
                      <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getCategoryColor(item.category)}`}>
                        {item.category.replace('_', ' ')}
                      </span>
                    )}
                    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getPriorityColor(item.priority_score)}`}>
                      {getPriorityLabel(item.priority_score)} Priority
                    </span>
                    {!item.is_processed && (
                      <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-yellow-100 text-yellow-800">
                        Processing...
                      </span>
                    )}
                  </div>
                  
                  <span className="text-sm text-gray-500">
                    {new Date(item.created_at).toLocaleDateString('en-US', {
                      month: 'short',
                      day: 'numeric',
                      hour: '2-digit',
                      minute: '2-digit'
                    })}
                  </span>
                </div>
                
                <p className="text-gray-900 text-sm leading-relaxed mb-3">
                  {item.text}
                </p>
                
                <div className="flex items-center space-x-4 text-xs text-gray-500">
                  {item.user_email && (
                    <span>👤 {item.user_email}</span>
                  )}
                  {item.page_url && (
                    <span className="truncate max-w-xs">
                      🔗 {item.page_url}
                    </span>
                  )}
                  {item.sentiment_score && (
                    <span>
                      📊 Sentiment: {item.sentiment_score.toFixed(2)}
                    </span>
                  )}
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
      
      <div className="p-4 bg-gray-50 text-center">
        <button className="text-primary-600 hover:text-primary-700 text-sm font-medium">
          View all feedback →
        </button>
      </div>
    </div>
  )
}