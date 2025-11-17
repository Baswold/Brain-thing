import { useQuery } from '@tanstack/react-query'
import { goalsApi } from '../services/api'
import { Target, TrendingUp, Clock } from 'lucide-react'
import { format } from 'date-fns'

export default function Goals() {
  const { data: goals } = useQuery({
    queryKey: ['goals'],
    queryFn: async () => (await goalsApi.getGoals()).data,
  })

  const { data: tasks } = useQuery({
    queryKey: ['tasks'],
    queryFn: async () => (await goalsApi.getTasks({ completed: false })).data,
  })

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-white mb-2 flex items-center gap-3">
          <Target className="w-8 h-8 text-purple-500" />
          Long-Term Goals
        </h1>
        <p className="text-slate-400">
          Navigate your life - from daily actions to decade-long aspirations
        </p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-slate-400 text-sm">Active Goals</p>
              <p className="text-3xl font-bold text-white mt-1">
                {goals?.filter((g: any) => g.status === 'active').length || 0}
              </p>
            </div>
            <Target className="w-10 h-10 text-purple-500" />
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-slate-400 text-sm">Pending Tasks</p>
              <p className="text-3xl font-bold text-white mt-1">
                {tasks?.length || 0}
              </p>
            </div>
            <Clock className="w-10 h-10 text-blue-500" />
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-slate-400 text-sm">Avg Progress</p>
              <p className="text-3xl font-bold text-white mt-1">
                {goals && goals.length > 0
                  ? (
                      (goals.reduce(
                        (sum: number, g: any) => sum + (g.current_progress || 0),
                        0
                      ) /
                        goals.length) *
                      100
                    ).toFixed(0)
                  : '0'}
                %
              </p>
            </div>
            <TrendingUp className="w-10 h-10 text-green-500" />
          </div>
        </div>
      </div>

      {/* Goals List */}
      <div className="card">
        <h2 className="text-xl font-bold text-white mb-4">Your Goals</h2>

        {goals && goals.length > 0 ? (
          <div className="space-y-4">
            {goals.map((goal: any) => (
              <div
                key={goal.id}
                className="p-4 bg-slate-700 rounded-lg hover:bg-slate-600 transition-colors"
              >
                <div className="flex items-start justify-between mb-3">
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-2">
                      <h3 className="text-lg font-semibold text-white">
                        {goal.title}
                      </h3>
                      <span className="px-2 py-1 bg-purple-900 text-purple-300 rounded text-xs">
                        {goal.timeframe}
                      </span>
                    </div>
                    {goal.description && (
                      <p className="text-slate-400 text-sm">{goal.description}</p>
                    )}
                  </div>
                  <div className="text-right ml-4">
                    <div className="text-sm text-slate-400">Importance</div>
                    <div className="text-lg font-bold text-white">
                      {((goal.importance || 0.5) * 100).toFixed(0)}%
                    </div>
                  </div>
                </div>

                {/* Progress Bar */}
                <div className="mb-3">
                  <div className="flex items-center justify-between text-sm mb-1">
                    <span className="text-slate-400">Progress</span>
                    <span className="text-white">
                      {((goal.current_progress || 0) * 100).toFixed(0)}%
                    </span>
                  </div>
                  <div className="w-full bg-slate-600 rounded-full h-2">
                    <div
                      className="bg-purple-600 h-2 rounded-full transition-all"
                      style={{ width: `${(goal.current_progress || 0) * 100}%` }}
                    />
                  </div>
                </div>

                {/* Footer */}
                <div className="flex items-center justify-between text-sm">
                  {goal.target_date && (
                    <span className="text-slate-400">
                      Target: {format(new Date(goal.target_date), 'MMM d, yyyy')}
                    </span>
                  )}
                  {goal.drift_score > 0.5 && (
                    <span className="text-red-400 flex items-center gap-1">
                      <TrendingUp className="w-4 h-4 rotate-180" />
                      Drifting off track
                    </span>
                  )}
                  {goal.drift_score <= 0.5 && (
                    <span className="text-green-400 flex items-center gap-1">
                      <TrendingUp className="w-4 h-4" />
                      On track
                    </span>
                  )}
                </div>

                {goal.motivation && (
                  <div className="mt-3 p-3 bg-slate-800 rounded">
                    <div className="text-xs text-slate-500 mb-1">Why this matters:</div>
                    <div className="text-sm text-slate-300">{goal.motivation}</div>
                  </div>
                )}
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center text-slate-400 py-8">
            No goals yet. Set your first goal to start navigating your life!
          </div>
        )}
      </div>
    </div>
  )
}
