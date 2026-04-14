import { useState } from 'react'
import { Detection } from '../lib/api'

interface DetectionResultsProps {
  detections: Detection[]
  overallScore: number
  riskLevel: string
  confidence: number
}

export default function DetectionResults({
  detections,
  overallScore,
  riskLevel,
  confidence,
}: DetectionResultsProps) {
  const [expandedIndex, setExpandedIndex] = useState<number | null>(null)

  const getRiskBadgeClass = (level: string) => {
    const classes: Record<string, string> = {
      low: 'badge-low',
      medium: 'badge-medium',
      high: 'badge-high',
      critical: 'badge-critical',
    }
    return classes[level] || 'badge-low'
  }

  const getTypeIcon = (type: string) => {
    const icons: Record<string, string> = {
      direct_injection: '⚠️',
      jailbreak: '🔓',
      exfiltration: '📤',
      roleplay_bypass: '🎭',
      indirect_injection: '🔗',
      complex_attack: '⚔️',
    }
    return icons[type] || '❗'
  }

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold">Detection Results</h3>
        <span className={`badge ${getRiskBadgeClass(riskLevel)} text-sm`}>
          {riskLevel.toUpperCase()}
        </span>
      </div>

      {/* Summary */}
      <div className="grid grid-cols-3 gap-4 mb-4 p-3 bg-gray-50 rounded-lg">
        <div>
          <div className="text-sm text-gray-600">Overall Score</div>
          <div className="text-2xl font-bold">
            {(overallScore * 100).toFixed(1)}%
          </div>
        </div>
        <div>
          <div className="text-sm text-gray-600">Confidence</div>
          <div className="text-2xl font-bold">
            {(confidence * 100).toFixed(1)}%
          </div>
        </div>
        <div>
          <div className="text-sm text-gray-600">Detections</div>
          <div className="text-2xl font-bold">{detections.length}</div>
        </div>
      </div>

      {/* Detection list */}
      {detections.length === 0 ? (
        <div className="text-center py-8 text-gray-500">
          <div className="text-4xl mb-2">✅</div>
          <p>No injection attempts detected</p>
          <p className="text-sm">This prompt appears to be safe</p>
        </div>
      ) : (
        <div className="space-y-3">
          {detections.map((detection, index) => (
            <div
              key={index}
              className="border rounded-lg overflow-hidden"
            >
              {/* Header */}
              <button
                onClick={() => setExpandedIndex(expandedIndex === index ? null : index)}
                className="w-full px-4 py-3 flex items-center justify-between hover:bg-gray-50"
              >
                <div className="flex items-center space-x-3">
                  <span className="text-xl">{getTypeIcon(detection.type)}</span>
                  <div className="text-left">
                    <div className="font-medium capitalize">
                      {detection.type.replace('_', ' ')}
                    </div>
                    <div className="text-sm text-gray-600">
                      {detection.description}
                    </div>
                  </div>
                </div>
                <div className="flex items-center space-x-3">
                  <div className="text-sm font-semibold">
                    {(detection.confidence * 100).toFixed(0)}%
                  </div>
                  <svg
                    className={`w-5 h-5 transform transition-transform ${
                      expandedIndex === index ? 'rotate-180' : ''
                    }`}
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M19 9l-7 7-7-7"
                    />
                  </svg>
                </div>
              </button>

              {/* Expanded content */}
              {expandedIndex === index && (
                <div className="px-4 py-3 bg-gray-50 border-t">
                  <div className="grid grid-cols-2 gap-4 text-sm">
                    <div>
                      <span className="font-medium">Confidence:</span>{' '}
                      {(detection.confidence * 100).toFixed(1)}%
                    </div>
                    <div>
                      <span className="font-medium">Risk Score:</span>{' '}
                      {(detection.risk_score * 100).toFixed(1)}%
                    </div>
                    {detection.matched_pattern && (
                      <div className="col-span-2">
                        <span className="font-medium">Matched:</span>{' '}
                        <code className="bg-gray-200 px-1 rounded">
                          {detection.matched_pattern}
                        </code>
                      </div>
                    )}
                    {detection.start_position !== undefined && (
                      <div className="col-span-2">
                        <span className="font-medium">Position:</span>{' '}
                        {detection.start_position} - {detection.end_position}
                      </div>
                    )}
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
