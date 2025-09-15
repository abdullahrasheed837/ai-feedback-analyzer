'use client'

import { FeedbackAnalytics } from '../types'

interface StatsGridProps {
  analytics: FeedbackAnalytics
}

export default function StatsGrid({ analytics }: StatsGridProps) {
  const stats = [
    {
      name: 'Total Feedback',
      value: analytics.total_feedback.toLocaleString(),
      change: '+12%',
      changeType: 'positive',
      icon: '💬'
    },
    {
      name: 'Processed',
      value: analytics.processed_feedback.toLocaleString(),
      change: `${Math.round((analytics.processed_feedback / analytics.total_feedback) * 100)}%`,
      changeType: 'neutral',
      icon: '🤖'
    },
    {
      name: 'Avg Sentiment',
      value: calculateAvgSentiment(analytics.sentiment_distribution),
      change: '+0.2',
      changeType: 'positive',
      icon: '😊'
    },
    {
      name: 'Active Clusters',
      value: analytics.recent_clusters.length.toString(),
      change: '+3',
      changeType: 'positive',
      icon: '🔗'
    }
  ]

  return (
    <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
      {stats.map((stat) => (
        <div
          key={stat.name}
          className="relative overflow-hidden rounded-lg bg-white px-4 py-5 shadow-sm sm:px-6 sm:py-6"
        >
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <span className="text-2xl">{stat.icon}</span>
            </div>
            <div className="ml-5 w-0 flex-1">
              <dl>
                <dt className="truncate text-sm font-medium text-gray-500">
                  {stat.name}
                </dt>
                <dd className="flex items-baseline">
                  <div className="text-2xl font-semibold text-gray-900">
                    {stat.value}
                  </div>
                  <div className={`ml-2 flex items-baseline text-sm font-semibold ${
                    stat.changeType === 'positive' ? 'text-green-600' : 
                    stat.changeType === 'negative' ? 'text-red-600' : 'text-gray-600'
                  }`}>
                    {stat.change}
                  </div>
                </dd>
              </dl>
            </div>
          </div>
        </div>
      ))}
    </div>
  )
}

function calculateAvgSentiment(sentimentDist: Record<string, number>): string {
  const total = Object.values(sentimentDist).reduce((a, b) => a + b, 0)
  if (total === 0) return '0.0'
  
  // Calculate weighted average
  let weightedSum = 0
  const weights = {
    'Very Negative': -1,
    'Negative': -0.5,
    'Neutral': 0,
    'Positive': 0.5,
    'Very Positive': 1
  }
  
  Object.entries(sentimentDist).forEach(([sentiment, count]) => {
    const weight = weights[sentiment as keyof typeof weights] || 0
    weightedSum += weight * count
  })
  
  return (weightedSum / total).toFixed(1)
}