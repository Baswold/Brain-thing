import { useQuery } from '@tanstack/react-query'
import { timelineApi, plannerApi, financialApi } from '../services/api'
import { Activity, TrendingUp, AlertCircle, CheckCircle2 } from 'lucide-react'

export default function Dashboard() {
  const { data: stats } = useQuery({
    queryKey: ['timeline-stats'],
    queryFn: async () => (await timelineApi.getStats()).data,
  })

  const { data: energyProfile } = useQuery({
    queryKey: ['energy-profile'],
    queryFn: async () => (await plannerApi.getEnergyProfile()).data,
  })

  const { data: financialInsights } = useQuery({
    queryKey: ['financial-insights'],
    queryFn: async () => (await financialApi.getInsights(30)).data,
  })

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-white mb-2">Dashboard</h1>
        <p className="text-slate-400">
          Your life at a glance - unified and intelligent
        </p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-slate-400 text-sm">Total Events</p>
              <p className="text-3xl font-bold text-white mt-1">
                {stats?.total_events?.toLocaleString() || '0'}
              </p>
            </div>
            <Activity className="w-10 h-10 text-primary-500" />
          </div>
          <p className="text-xs text-slate-500 mt-2">
            {stats?.days_tracked || 0} days tracked
          </p>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-slate-400 text-sm">Monthly Spending</p>
              <p className="text-3xl font-bold text-white mt-1">
                ${financialInsights?.daily_average
                  ? (financialInsights.daily_average * 30).toFixed(0)
                  : '0'}
              </p>
            </div>
            <TrendingUp className="w-10 h-10 text-green-500" />
          </div>
          <p className="text-xs text-slate-500 mt-2">
            {financialInsights?.active_subscriptions || 0} active subscriptions
          </p>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-slate-400 text-sm">Peak Energy</p>
              <p className="text-3xl font-bold text-white mt-1">
                {energyProfile?.energy_by_hour
                  ? Object.entries(energyProfile.energy_by_hour)
                      .sort(([, a], [, b]) => (b as number) - (a as number))[0][0]
                  : '9'}:00
              </p>
            </div>
            <CheckCircle2 className="w-10 h-10 text-yellow-500" />
          </div>
          <p className="text-xs text-slate-500 mt-2">
            Best time for focused work
          </p>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-slate-400 text-sm">Event Types</p>
              <p className="text-3xl font-bold text-white mt-1">
                {stats?.events_by_type
                  ? Object.keys(stats.events_by_type).length
                  : '0'}
              </p>
            </div>
            <AlertCircle className="w-10 h-10 text-purple-500" />
          </div>
          <p className="text-xs text-slate-500 mt-2">
            Categories of life tracked
          </p>
        </div>
      </div>

      {/* Recent Activity */}
      <div className="card">
        <h2 className="text-xl font-bold text-white mb-4">Recent Activity</h2>
        <div className="space-y-3">
          {stats?.events_by_type && Object.entries(stats.events_by_type).map(([type, count]) => (
            <div key={type} className="flex items-center justify-between">
              <div className="flex items-center">
                <div className="w-2 h-2 rounded-full bg-primary-500 mr-3"></div>
                <span className="text-slate-300 capitalize">
                  {type.replace('_', ' ')}
                </span>
              </div>
              <span className="text-slate-400">{count as number}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Quick Actions */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="card hover:border-primary-500 transition-colors cursor-pointer">
          <h3 className="text-lg font-semibold text-white mb-2">
            View Timeline
          </h3>
          <p className="text-slate-400 text-sm">
            Explore your complete life history
          </p>
        </div>

        <div className="card hover:border-primary-500 transition-colors cursor-pointer">
          <h3 className="text-lg font-semibold text-white mb-2">
            Auto-Schedule Tasks
          </h3>
          <p className="text-slate-400 text-sm">
            Let AI optimize your calendar
          </p>
        </div>

        <div className="card hover:border-primary-500 transition-colors cursor-pointer">
          <h3 className="text-lg font-semibold text-white mb-2">
            Financial Insights
          </h3>
          <p className="text-slate-400 text-sm">
            Find zombie subscriptions
          </p>
        </div>
      </div>
    </div>
  )
}
