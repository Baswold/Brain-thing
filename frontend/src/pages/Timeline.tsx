import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { timelineApi } from '../services/api'
import { Search, Filter } from 'lucide-react'
import { format } from 'date-fns'

export default function Timeline() {
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedType, setSelectedType] = useState<string>('')

  const { data: events, isLoading } = useQuery({
    queryKey: ['timeline-events', selectedType],
    queryFn: async () => {
      const response = await timelineApi.getEvents({
        eventTypes: selectedType || undefined,
        limit: 100,
      })
      return response.data
    },
  })

  const { data: searchResults } = useQuery({
    queryKey: ['timeline-search', searchQuery],
    queryFn: async () => {
      if (!searchQuery) return null
      const response = await timelineApi.searchEvents(searchQuery)
      return response.data
    },
    enabled: searchQuery.length > 0,
  })

  const displayEvents = searchQuery ? searchResults : events

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-white mb-2">Life Timeline</h1>
        <p className="text-slate-400">
          Your complete history in one continuous stream
        </p>
      </div>

      {/* Search & Filters */}
      <div className="flex gap-4">
        <div className="flex-1 relative">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-slate-400 w-5 h-5" />
          <input
            type="text"
            placeholder="Search your life... 'Japan trip' or 'career decisions'"
            className="input w-full pl-10"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
          />
        </div>

        <select
          className="input"
          value={selectedType}
          onChange={(e) => setSelectedType(e.target.value)}
        >
          <option value="">All Types</option>
          <option value="email">Email</option>
          <option value="meeting">Meeting</option>
          <option value="note">Note</option>
          <option value="transaction">Transaction</option>
          <option value="workout">Workout</option>
          <option value="decision">Decision</option>
        </select>
      </div>

      {/* Timeline */}
      <div className="space-y-4">
        {isLoading && (
          <div className="card text-center text-slate-400">
            Loading your timeline...
          </div>
        )}

        {displayEvents && displayEvents.length === 0 && (
          <div className="card text-center text-slate-400">
            No events found. Start tracking your life!
          </div>
        )}

        {displayEvents?.map((event: any) => (
          <div key={event.id} className="card hover:border-primary-500 transition-colors">
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <div className="flex items-center gap-3 mb-2">
                  <span className={`
                    px-2 py-1 rounded text-xs font-medium
                    ${event.event_type === 'meeting' ? 'bg-blue-900 text-blue-300' :
                      event.event_type === 'workout' ? 'bg-green-900 text-green-300' :
                      event.event_type === 'transaction' ? 'bg-yellow-900 text-yellow-300' :
                      'bg-slate-700 text-slate-300'}
                  `}>
                    {event.event_type}
                  </span>
                  <span className="text-sm text-slate-400">
                    {format(new Date(event.timestamp), 'MMM d, yyyy • h:mm a')}
                  </span>
                </div>

                <h3 className="text-lg font-semibold text-white mb-1">
                  {event.title}
                </h3>

                {event.description && (
                  <p className="text-slate-400 text-sm mb-2">
                    {event.description}
                  </p>
                )}

                {event.tags && event.tags.length > 0 && (
                  <div className="flex gap-2 mt-2">
                    {event.tags.map((tag: string) => (
                      <span
                        key={tag}
                        className="px-2 py-1 bg-slate-700 text-slate-300 rounded text-xs"
                      >
                        #{tag}
                      </span>
                    ))}
                  </div>
                )}
              </div>

              <div className="text-right">
                <div className="text-sm text-slate-400">
                  Importance
                </div>
                <div className="text-lg font-bold text-white">
                  {((event.importance_score || 0.5) * 100).toFixed(0)}%
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
