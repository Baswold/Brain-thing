import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { knowledgeApi } from '../services/api'
import { Search, Brain } from 'lucide-react'

export default function Knowledge() {
  const [topic, setTopic] = useState('')
  const [searchTopic, setSearchTopic] = useState('')

  const { data: context, isLoading } = useQuery({
    queryKey: ['knowledge-context', searchTopic],
    queryFn: async () => {
      if (!searchTopic) return null
      const response = await knowledgeApi.getContext(searchTopic)
      return response.data
    },
    enabled: searchTopic.length > 0,
  })

  const handleSearch = () => {
    setSearchTopic(topic)
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-white mb-2 flex items-center gap-3">
          <Brain className="w-8 h-8 text-primary-500" />
          Knowledge Graph
        </h1>
        <p className="text-slate-400">
          Your personal knowledge base - connecting everything you know
        </p>
      </div>

      {/* Search */}
      <div className="card">
        <div className="flex gap-4">
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-slate-400 w-5 h-5" />
            <input
              type="text"
              placeholder="Search for a topic... 'Japan trip planning' or 'career change'"
              className="input w-full pl-10"
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
            />
          </div>
          <button onClick={handleSearch} className="btn-primary">
            Search Knowledge
          </button>
        </div>
      </div>

      {/* Results */}
      {isLoading && (
        <div className="card text-center text-slate-400">
          Searching your knowledge base...
        </div>
      )}

      {context && (
        <div className="space-y-6">
          {/* Summary */}
          <div className="card bg-primary-900/20 border-primary-700">
            <p className="text-primary-200">{context.summary}</p>
          </div>

          {/* Entities */}
          {context.entities && context.entities.length > 0 && (
            <div className="card">
              <h2 className="text-xl font-bold text-white mb-4">
                Related Entities ({context.entities.length})
              </h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {context.entities.map((entity: any) => (
                  <div key={entity.id} className="p-4 bg-slate-700 rounded-lg">
                    <div className="flex items-center justify-between mb-2">
                      <h3 className="font-semibold text-white">{entity.name}</h3>
                      <span className="text-xs px-2 py-1 bg-slate-600 text-slate-300 rounded">
                        {entity.entity_type}
                      </span>
                    </div>
                    {entity.description && (
                      <p className="text-sm text-slate-400">{entity.description}</p>
                    )}
                    <div className="mt-2 flex items-center justify-between text-xs">
                      <span className="text-slate-500">
                        Mentioned {entity.mention_count} times
                      </span>
                      <span className="text-slate-500">
                        Importance: {((entity.importance || 0.5) * 100).toFixed(0)}%
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Stats */}
          <div className="grid grid-cols-3 gap-6">
            <div className="card text-center">
              <div className="text-3xl font-bold text-white">
                {context.entities?.length || 0}
              </div>
              <div className="text-slate-400 text-sm mt-1">Entities</div>
            </div>
            <div className="card text-center">
              <div className="text-3xl font-bold text-white">
                {context.notes_count || 0}
              </div>
              <div className="text-slate-400 text-sm mt-1">Notes</div>
            </div>
            <div className="card text-center">
              <div className="text-3xl font-bold text-white">
                {context.events_count || 0}
              </div>
              <div className="text-slate-400 text-sm mt-1">Events</div>
            </div>
          </div>
        </div>
      )}

      {!searchTopic && (
        <div className="card text-center text-slate-400">
          Search for a topic to explore your knowledge graph
        </div>
      )}
    </div>
  )
}
