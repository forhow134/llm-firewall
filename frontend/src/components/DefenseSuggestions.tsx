import { DefenseSuggestion } from '../lib/api'

interface DefenseSuggestionsProps {
  suggestions: DefenseSuggestion[]
}

export default function DefenseSuggestions({ suggestions }: DefenseSuggestionsProps) {
  if (suggestions.length === 0) return null

  const getPriorityColor = (priority: string) => {
    const colors: Record<string, string> = {
      high: 'border-red-500 bg-red-50',
      medium: 'border-yellow-500 bg-yellow-50',
      low: 'border-green-500 bg-green-50',
    }
    return colors[priority] || 'border-gray-500 bg-gray-50'
  }

  const getPriorityBadge = (priority: string) => {
    const classes: Record<string, string> = {
      high: 'bg-red-100 text-red-800',
      medium: 'bg-yellow-100 text-yellow-800',
      low: 'bg-green-100 text-green-800',
    }
    return classes[priority] || 'bg-gray-100 text-gray-800'
  }

  const getCategoryIcon = (category: string) => {
    const icons: Record<string, string> = {
      'Input Validation': '🔒',
      'Access Control': '🛡️',
      'Information Security': '🔐',
      'Context Management': '📋',
      'Data Handling': '💾',
      'Advanced Protection': '⚙️',
      'General Security': '✅',
    }
    return icons[category] || '💡'
  }

  return (
    <div className="card">
      <h3 className="text-lg font-semibold mb-4">Defense Suggestions</h3>

      <div className="space-y-3">
        {suggestions.map((suggestion, index) => (
          <div
            key={index}
            className={`border-l-4 rounded-lg p-4 ${getPriorityColor(suggestion.priority)}`}
          >
            <div className="flex items-start justify-between mb-2">
              <div className="flex items-center space-x-2">
                <span className="text-xl">{getCategoryIcon(suggestion.category)}</span>
                <div>
                  <h4 className="font-medium">{suggestion.suggestion}</h4>
                  <p className="text-sm text-gray-600">{suggestion.category}</p>
                </div>
              </div>
              <span className={`badge ${getPriorityBadge(suggestion.priority)}`}>
                {suggestion.priority}
              </span>
            </div>

            <p className="text-sm text-gray-700 mt-2">
              {suggestion.implementation}
            </p>
          </div>
        ))}
      </div>
    </div>
  )
}
