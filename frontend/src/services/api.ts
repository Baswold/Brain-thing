import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Timeline API
export const timelineApi = {
  getEvents: (params?: {
    startDate?: string
    endDate?: string
    eventTypes?: string
    tags?: string
    limit?: number
    offset?: number
  }) => api.get('/api/timeline/events', { params }),

  searchEvents: (query: string, params?: {
    eventTypes?: string
    startDate?: string
    endDate?: string
    limit?: number
  }) => api.get('/api/timeline/search', { params: { query, ...params } }),

  createEvent: (data: any) => api.post('/api/timeline/events', data),

  getStats: () => api.get('/api/timeline/stats'),

  getSnapshot: (date: string, daysWindow?: number) =>
    api.get('/api/timeline/snapshot', { params: { date, days_window: daysWindow } }),
}

// Planner API
export const plannerApi = {
  autoSchedule: (data: {
    start_date: string
    end_date: string
    unscheduled_only?: boolean
  }) => api.post('/api/planner/auto-schedule', data),

  getAvailableSlots: (params: {
    start_date: string
    end_date?: string
    min_duration_minutes?: number
  }) => api.get('/api/planner/available-slots', { params }),

  getEnergyProfile: () => api.get('/api/planner/energy-profile'),

  getGoalAllocation: (weeklyHours?: number) =>
    api.get('/api/planner/goal-allocation', {
      params: { weekly_hours_available: weeklyHours },
    }),

  detectDrift: (goalId: number, daysLookback?: number) =>
    api.get(`/api/planner/drift/${goalId}`, {
      params: { days_lookback: daysLookback },
    }),
}

// Knowledge API
export const knowledgeApi = {
  getContext: (topic: string, maxResults?: number) =>
    api.get(`/api/knowledge/context/${topic}`, {
      params: { max_results: maxResults },
    }),

  createEntity: (data: {
    name: string
    entity_type: string
    description?: string
    properties?: any
  }) => api.post('/api/knowledge/entities', data),

  getRelatedEntities: (entityId: number, params?: {
    max_depth?: number
    min_strength?: number
  }) => api.get(`/api/knowledge/entities/${entityId}/related`, { params }),

  createNote: (data: {
    title?: string
    content: string
    tags?: string[]
  }) => api.post('/api/knowledge/notes', data),
}

// Financial API
export const financialApi = {
  detectSubscriptions: (lookbackDays?: number) =>
    api.post('/api/financial/subscriptions/detect', null, {
      params: { lookback_days: lookbackDays },
    }),

  detectZombies: () => api.post('/api/financial/subscriptions/zombies'),

  getInsights: (periodDays?: number) =>
    api.get('/api/financial/insights', {
      params: { period_days: periodDays },
    }),

  checkBudgets: () => api.get('/api/financial/budgets/check'),
}

// Health API
export const healthApi = {
  logMetric: (data: {
    metric_type: string
    value: number
    unit: string
    timestamp: string
    source?: string
  }) => api.post('/api/health/metrics', data),

  getMetrics: (metricType: string, params?: {
    start_date?: string
    end_date?: string
  }) => api.get(`/api/health/metrics/${metricType}`, { params }),

  logWorkout: (data: any) => api.post('/api/health/workouts', data),

  createExperiment: (data: any) => api.post('/api/health/experiments', data),

  getExperiments: (activeOnly?: boolean) =>
    api.get('/api/health/experiments', {
      params: { active_only: activeOnly },
    }),
}

// Goals API
export const goalsApi = {
  getGoals: (status?: string) =>
    api.get('/api/goals/goals', { params: { status } }),

  createGoal: (data: {
    title: string
    description?: string
    timeframe: string
    target_date?: string
    category?: string
    importance?: number
    motivation?: string
  }) => api.post('/api/goals/goals', data),

  getTasks: (params?: {
    goal_id?: number
    completed?: boolean
  }) => api.get('/api/goals/tasks', { params }),

  createTask: (data: {
    title: string
    description?: string
    goal_id?: number
    estimated_duration_minutes?: number
    required_energy_level?: number
    preferred_time_of_day?: string
    deadline?: string
    priority?: number
  }) => api.post('/api/goals/tasks', data),

  completeTask: (taskId: number) =>
    api.patch(`/api/goals/tasks/${taskId}/complete`),
}
