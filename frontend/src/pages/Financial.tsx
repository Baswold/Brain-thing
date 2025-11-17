import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { financialApi } from '../services/api'
import { DollarSign, TrendingUp, AlertTriangle, Trash2 } from 'lucide-react'

export default function Financial() {
  const queryClient = useQueryClient()

  const { data: insights } = useQuery({
    queryKey: ['financial-insights'],
    queryFn: async () => (await financialApi.getInsights(30)).data,
  })

  const detectZombiesMutation = useMutation({
    mutationFn: () => financialApi.detectZombies(),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['financial-zombies'] })
    },
  })

  const { data: zombies } = useQuery({
    queryKey: ['financial-zombies'],
    queryFn: async () => (await financialApi.detectZombies()).data,
    enabled: false,
  })

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-white mb-2 flex items-center gap-3">
          <DollarSign className="w-8 h-8 text-green-500" />
          Financial Intelligence
        </h1>
        <p className="text-slate-400">
          Subscription tracking, spending insights, and zombie cost detection
        </p>
      </div>

      {/* Overview Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-slate-400 text-sm">Monthly Spending</p>
              <p className="text-3xl font-bold text-white mt-1">
                ${insights?.daily_average
                  ? (insights.daily_average * 30).toFixed(0)
                  : '0'}
              </p>
            </div>
            <TrendingUp className="w-10 h-10 text-green-500" />
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-slate-400 text-sm">Subscriptions</p>
              <p className="text-3xl font-bold text-white mt-1">
                {insights?.active_subscriptions || 0}
              </p>
            </div>
            <DollarSign className="w-10 h-10 text-blue-500" />
          </div>
          <p className="text-xs text-slate-500 mt-2">
            ${insights?.monthly_subscription_cost?.toFixed(0) || '0'}/month
          </p>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-slate-400 text-sm">Daily Average</p>
              <p className="text-3xl font-bold text-white mt-1">
                ${insights?.daily_average?.toFixed(2) || '0'}
              </p>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-slate-400 text-sm">Transactions</p>
              <p className="text-3xl font-bold text-white mt-1">
                {insights?.total_transactions || 0}
              </p>
            </div>
          </div>
          <p className="text-xs text-slate-500 mt-2">Last 30 days</p>
        </div>
      </div>

      {/* Zombie Subscriptions */}
      <div className="card">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <Trash2 className="w-6 h-6 text-red-500" />
            Zombie Cost Detection
          </h2>
          <button
            onClick={() => detectZombiesMutation.mutate()}
            disabled={detectZombiesMutation.isPending}
            className="btn-primary"
          >
            {detectZombiesMutation.isPending ? 'Scanning...' : 'Scan for Zombies'}
          </button>
        </div>

        {zombies && zombies.zombie_count > 0 && (
          <div className="space-y-3">
            <div className="p-4 bg-red-900/20 border border-red-700 rounded-lg">
              <p className="text-red-300 font-semibold">
                Found {zombies.zombie_count} zombie subscriptions!
              </p>
              <p className="text-red-200 text-sm mt-1">
                You could save ${zombies.monthly_waste_estimate?.toFixed(0)}/month by canceling these
              </p>
            </div>

            {zombies.subscriptions?.map((sub: any) => (
              <div key={sub.id} className="p-4 bg-slate-700 rounded-lg">
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="font-semibold text-white">{sub.name}</h3>
                    <p className="text-sm text-slate-400">{sub.merchant}</p>
                  </div>
                  <div className="text-right">
                    <div className="text-lg font-bold text-white">
                      ${sub.amount}/{sub.billing_cycle}
                    </div>
                    <div className="text-sm text-red-400">
                      Zombie Score: {(sub.zombie_score * 100).toFixed(0)}%
                    </div>
                  </div>
                </div>
                {sub.last_used_date && (
                  <p className="text-xs text-slate-500 mt-2">
                    Last used: {new Date(sub.last_used_date).toLocaleDateString()}
                  </p>
                )}
              </div>
            ))}
          </div>
        )}

        {zombies && zombies.zombie_count === 0 && (
          <div className="text-center text-slate-400 py-8">
            No zombie subscriptions found! Your finances are optimized. 🎉
          </div>
        )}

        {!zombies && (
          <div className="text-center text-slate-400 py-8">
            Click "Scan for Zombies" to find unused subscriptions
          </div>
        )}
      </div>

      {/* Spending by Category */}
      <div className="card">
        <h2 className="text-xl font-bold text-white mb-4">
          Spending by Category
        </h2>
        <div className="space-y-3">
          {insights?.by_category && Object.entries(insights.by_category)
            .sort(([, a], [, b]) => (b as number) - (a as number))
            .map(([category, amount]) => (
              <div key={category} className="flex items-center justify-between">
                <div className="flex items-center flex-1">
                  <span className="text-slate-300 capitalize w-32">
                    {category}
                  </span>
                  <div className="flex-1 mx-4 bg-slate-700 rounded-full h-2">
                    <div
                      className="bg-green-600 h-2 rounded-full"
                      style={{
                        width: `${((amount as number) / insights.total_spent) * 100}%`,
                      }}
                    />
                  </div>
                </div>
                <span className="text-white font-semibold w-24 text-right">
                  ${(amount as number).toFixed(0)}
                </span>
              </div>
            ))}
        </div>
      </div>
    </div>
  )
}
