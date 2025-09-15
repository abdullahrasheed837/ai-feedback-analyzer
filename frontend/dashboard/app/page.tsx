'use client'

import { useState, useEffect } from 'react'
import DashboardLayout from '../components/DashboardLayout'
import StatsGrid from '../components/StatsGrid'
import FeedbackChart from '../components/FeedbackChart'
import RecentFeedback from '../components/RecentFeedback'
import CategoryDistribution from '../components/CategoryDistribution'
import { FeedbackAnalytics, Feedback } from '../types'

export default function Dashboard() {
  const [analytics, setAnalytics] = useState<FeedbackAnalytics | null>(null)
  const [recentFeedback, setRecentFeedback] = useState<Feedback[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchDashboardData()
  }, [])

  const fetchDashboardData = async () => {
    try {
      setLoading(true)
      
      // In a real app, you'd get the API key from authentication
      const apiKey = localStorage.getItem('api_key') || 'demo_key_12345'
      
      const [analyticsRes, feedbackRes] = await Promise.all([
        fetch(`${process.env.API_URL}/analytics/dashboard`, {
          headers: { 'X-API-Key': apiKey }
        }),
        fetch(`${process.env.API_URL}/feedback/list?limit=10`, {
          headers: { 'X-API-Key': apiKey }
        })
      ])

      if (analyticsRes.ok) {
        const analyticsData = await analyticsRes.json()
        setAnalytics(analyticsData)
      }

      if (feedbackRes.ok) {
        const feedbackData = await feedbackRes.json()
        setRecentFeedback(feedbackData)
      }
    } catch (error) {
      console.error('Error fetching dashboard data:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <DashboardLayout>
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500"></div>
        </div>
      </DashboardLayout>
    )
  }

  return (
    <DashboardLayout>
      <div className="space-y-6">
        {/* Header */}
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-600">Overview of your feedback analytics</p>
        </div>

        {/* Stats Grid */}
        {analytics && <StatsGrid analytics={analytics} />}

        {/* Charts Row */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <FeedbackChart />
          {analytics && <CategoryDistribution analytics={analytics} />}
        </div>

        {/* Recent Feedback */}
        <RecentFeedback feedback={recentFeedback} />
      </div>
    </DashboardLayout>
  )
}