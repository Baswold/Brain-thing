import { useState } from 'react'
import { useQuery, useMutation } from '@tanstack/react-query'
import { plannerApi, goalsApi } from '../services/api'
import { Calendar, Zap, TrendingDown } from 'lucide-react'
import { format, addDays } from 'date-fns'

export default function Planner() {
  const [startDate] = useState(new Date())
  const [endDate] = useState(addDays(new Date(), 7))

  const { data: energyProfile } = useQuery({
    queryKey: ['energy-profile'],
    queryFn: async () => (await plannerApi.getEnergyProfile()).data,
  })

  const { data: tasks } = useQuery({
    queryKey: ['tasks'],
    queryFn: async () => (await goalsApi.getTasks({ completed: false })).data,
  })

  const { data: goalAllocation } = useQuery({
    queryKey: ['goal-allocation'],
    queryFn: async () => (await plannerApi.getGoalAllocation(20)).data,
  })

  const autoScheduleMutation = useMutation({
    mutationFn: async () => {
      return await plannerApi.autoSchedule({
        start_date: startDate.toISOString(),
        end_date: endDate.toISOString(),
        unscheduled_only: true,
      })
    },
  })

  const handleAutoSchedule = () => {
    autoScheduleMutation.mutate()
  }

  // Calculate peak energy hour
  const peakEnergyHour = energyProfile?.energy_by_hour
    ? Object.entries(energyProfile.energy_by_hour)
        .sort(([, a], [, b]) => (b as number) - (a as number))[0]
    : null

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-white mb-2">AI Planner</h1>
        <p className="text-slate-400">
          Intelligent scheduling based on your energy patterns and priorities
        </p>
      </div>

      {/* Auto Schedule Button */}
      <div className="card">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-xl font-bold text-white mb-1">
              Auto-Schedule Tasks
            </h2>
            <p className="text-slate-400 text-sm">
              Let AI find the perfect time slots for your {tasks?.length || 0} pending tasks
            </p>
          </div>
          <button
            onClick={handleAutoSchedule}
            disabled={autoScheduleMutation.isPending}
            className="btn-primary flex items-center gap-2"
          >
            <Calendar className="w-5 h-5" />
            {autoScheduleMutation.isPending ? 'Scheduling...' : 'Auto-Schedule'}
          </button>
        </div>

        {autoScheduleMutation.isSuccess && (
          <div className="mt-4 p-4 bg-green-900/20 border border-green-700 rounded-lg">
            <p className="text-green-300">
              Successfully scheduled {autoScheduleMutation.data.data.scheduled_count} tasks!
            </p>
          </div>
        )}
      </div>

      {/* Energy Profile */}
      <div className="card">
        <h2 className="text-xl font-bold text-white mb-4 flex items-center gap-2">
          <Zap className="w-6 h-6 text-yellow-500" />
          Your Energy Profile
        </h2>

        {peakEnergyHour && (
          <div className="mb-4 p-4 bg-yellow-900/20 border border-yellow-700 rounded-lg">
            <p className="text-yellow-300">
              Your peak energy is at {peakEnergyHour[0]}:00 ({((peakEnergyHour[1] as number) * 100).toFixed(0)}% energy level)
            </p>
            <p className="text-yellow-200 text-sm mt-1">
              Schedule your most important work during this time
            </p>
          </div>
        )}

        <div className="grid grid-cols-12 gap-2">
          {energyProfile?.energy_by_hour && Object.entries(energyProfile.energy_by_hour).map(([hour, energy]) => (
            <div key={hour} className="text-center">
              <div
                className="h-20 bg-gradient-to-t from-primary-600 to-primary-400 rounded"
                style={{ height: `${(energy as number) * 80}px` }}
              />
              <div className="text-xs text-slate-400 mt-1">{hour}h</div>
            </div>
          ))}
        </div>
      </div>

      {/* Goal Time Allocation */}
      <div className="card">
        <h2 className="text-xl font-bold text-white mb-4">
          Recommended Time Allocation
        </h2>
        <p className="text-slate-400 text-sm mb-4">
          Based on goal importance and deadlines
        </p>

        <div className="space-y-3">
          {goalAllocation?.map((allocation: any) => (
            <div key={allocation.goal_title} className="flex items-center justify-between">
              <span className="text-slate-300">{allocation.goal_title}</span>
              <div className="flex items-center gap-2">
                <div className="w-32 bg-slate-700 rounded-full h-2">
                  <div
                    className="bg-primary-600 h-2 rounded-full"
                    style={{ width: `${(allocation.allocated_hours / 20) * 100}%` }}
                  />
                </div>
                <span className="text-slate-400 text-sm w-16 text-right">
                  {allocation.allocated_hours.toFixed(1)}h/wk
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Pending Tasks */}
      <div className="card">
        <h2 className="text-xl font-bold text-white mb-4">Pending Tasks</h2>

        <div className="space-y-3">
          {tasks?.slice(0, 10).map((task: any) => (
            <div key={task.id} className="flex items-center justify-between p-3 bg-slate-700 rounded-lg">
              <div className="flex-1">
                <h3 className="text-white font-medium">{task.title}</h3>
                {task.deadline && (
                  <p className="text-sm text-slate-400">
                    Due: {format(new Date(task.deadline), 'MMM d, yyyy')}
                  </p>
                )}
              </div>
              <div className="text-right">
                <div className="text-sm text-slate-400">Priority</div>
                <div className="text-lg font-bold text-white">
                  {((task.priority || 0.5) * 100).toFixed(0)}%
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
