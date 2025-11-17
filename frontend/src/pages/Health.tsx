import { useQuery } from '@tanstack/react-query'
import { healthApi } from '../services/api'
import { Heart, Activity, TrendingUp } from 'lucide-react'

export default function Health() {
  const { data: experiments } = useQuery({
    queryKey: ['experiments'],
    queryFn: async () => (await healthApi.getExperiments(true)).data,
  })

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-white mb-2 flex items-center gap-3">
          <Heart className="w-8 h-8 text-red-500" />
          Health & Behavior Lab
        </h1>
        <p className="text-slate-400">
          Run experiments on yourself and track what actually works
        </p>
      </div>

      {/* Active Experiments */}
      <div className="card">
        <h2 className="text-xl font-bold text-white mb-4 flex items-center gap-2">
          <Activity className="w-6 h-6 text-green-500" />
          Active Experiments
        </h2>

        {experiments && experiments.length > 0 ? (
          <div className="space-y-4">
            {experiments.map((experiment: any) => (
              <div key={experiment.id} className="p-4 bg-slate-700 rounded-lg">
                <div className="flex items-start justify-between mb-2">
                  <div className="flex-1">
                    <h3 className="font-semibold text-white text-lg">
                      {experiment.title}
                    </h3>
                    {experiment.hypothesis && (
                      <p className="text-slate-400 text-sm mt-1">
                        Hypothesis: {experiment.hypothesis}
                      </p>
                    )}
                  </div>
                  <span className="px-3 py-1 bg-green-900 text-green-300 rounded text-sm">
                    Active
                  </span>
                </div>

                <div className="grid grid-cols-2 gap-4 mt-3">
                  <div>
                    <div className="text-xs text-slate-500">Duration</div>
                    <div className="text-white">{experiment.duration_days} days</div>
                  </div>
                  <div>
                    <div className="text-xs text-slate-500">Compliance</div>
                    <div className="text-white">
                      {experiment.compliance_rate
                        ? `${(experiment.compliance_rate * 100).toFixed(0)}%`
                        : 'N/A'}
                    </div>
                  </div>
                </div>

                {experiment.independent_variables && (
                  <div className="mt-3">
                    <div className="text-xs text-slate-500 mb-1">
                      What you're changing:
                    </div>
                    <div className="text-sm text-slate-300">
                      {JSON.stringify(experiment.independent_variables)}
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center text-slate-400 py-8">
            No active experiments. Start one to optimize your life!
          </div>
        )}
      </div>

      {/* Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-slate-400 text-sm">Experiments Run</p>
              <p className="text-3xl font-bold text-white mt-1">
                {experiments?.length || 0}
              </p>
            </div>
            <Activity className="w-10 h-10 text-blue-500" />
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-slate-400 text-sm">Avg Compliance</p>
              <p className="text-3xl font-bold text-white mt-1">
                {experiments && experiments.length > 0
                  ? (
                      (experiments.reduce(
                        (sum: number, e: any) => sum + (e.compliance_rate || 0),
                        0
                      ) /
                        experiments.length) *
                      100
                    ).toFixed(0)
                  : '0'}
                %
              </p>
            </div>
            <TrendingUp className="w-10 h-10 text-green-500" />
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-slate-400 text-sm">Insights Gained</p>
              <p className="text-3xl font-bold text-white mt-1">
                {experiments?.filter((e: any) => e.is_completed).length || 0}
              </p>
            </div>
            <Heart className="w-10 h-10 text-red-500" />
          </div>
        </div>
      </div>

      {/* Information */}
      <div className="card bg-primary-900/20 border-primary-700">
        <h3 className="text-lg font-semibold text-primary-200 mb-2">
          How Personal Experiments Work
        </h3>
        <ul className="text-primary-300 text-sm space-y-2">
          <li>• Choose variables to change (sleep time, caffeine, exercise, etc.)</li>
          <li>• Track dependent variables (mood, focus, energy, health metrics)</li>
          <li>• Run experiment for 2-4 weeks</li>
          <li>• Analyze actual impact with statistical significance</li>
          <li>• Make evidence-based decisions about your habits</li>
        </ul>
      </div>
    </div>
  )
}
