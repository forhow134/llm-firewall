import { Detection } from '../lib/api'

interface RiskHeatmapProps {
  prompt: string
  detections: Detection[]
}

export default function RiskHeatmap({ prompt, detections }: RiskHeatmapProps) {
  if (!prompt) return null

  // Sort detections by position
  const sortedDetections = [...detections]
    .filter(d => d.start_position !== undefined && d.end_position !== undefined)
    .sort((a, b) => (a.start_position || 0) - (b.start_position || 0))

  // Build highlighted text
  const segments: Array<{ text: string; detection?: Detection; key: number }> = []
  let currentPosition = 0

  sortedDetections.forEach((detection, index) => {
    const start = detection.start_position!
    const end = detection.end_position!

    // Add text before this detection
    if (start > currentPosition) {
      segments.push({
        text: prompt.slice(currentPosition, start),
        key: index * 2,
      })
    }

    // Add highlighted detection
    segments.push({
      text: prompt.slice(start, end),
      detection,
      key: index * 2 + 1,
    })

    currentPosition = end
  })

  // Add remaining text
  if (currentPosition < prompt.length) {
    segments.push({
      text: prompt.slice(currentPosition),
      key: sortedDetections.length * 2,
    })
  }

  const getHighlightClass = (type: string) => {
    const classes: Record<string, string> = {
      direct_injection: 'bg-red-200 border-b-2 border-red-500',
      jailbreak: 'bg-red-300 border-b-2 border-red-600',
      exfiltration: 'bg-orange-200 border-b-2 border-orange-500',
      roleplay_bypass: 'bg-yellow-200 border-b-2 border-yellow-500',
      indirect_injection: 'bg-orange-300 border-b-2 border-orange-600',
      complex_attack: 'bg-red-400 border-b-2 border-red-700',
    }
    return classes[type] || 'bg-gray-200 border-b-2 border-gray-500'
  }

  const getRiskColor = (riskScore: number) => {
    if (riskScore >= 0.8) return 'text-red-600'
    if (riskScore >= 0.6) return 'text-orange-600'
    if (riskScore >= 0.3) return 'text-yellow-600'
    return 'text-green-600'
  }

  return (
    <div className="card">
      <h3 className="text-lg font-semibold mb-3">Risk Heatmap</h3>
      
      {detections.length === 0 ? (
        <p className="text-gray-600">No issues detected in this prompt.</p>
      ) : (
        <>
          {/* Highlighted text */}
          <div className="bg-gray-50 rounded-lg p-4 mb-4 font-mono text-sm whitespace-pre-wrap break-words">
            {segments.map((segment) => (
              <span
                key={segment.key}
                className={segment.detection ? getHighlightClass(segment.detection.type) : ''}
                title={segment.detection?.description}
              >
                {segment.text}
              </span>
            ))}
          </div>

          {/* Legend */}
          <div className="flex flex-wrap gap-3 text-sm">
            {Object.entries(
              detections.reduce((acc, d) => {
                if (!acc[d.type]) {
                  acc[d.type] = d
                }
                return acc
              }, {} as Record<string, Detection>)
            ).map(([type, detection]) => (
              <div key={type} className="flex items-center space-x-2">
                <div className={`w-4 h-4 ${getHighlightClass(type)}`} />
                <span className="capitalize">{type.replace('_', ' ')}</span>
                <span className={`font-semibold ${getRiskColor(detection.risk_score)}`}>
                  ({(detection.risk_score * 100).toFixed(0)}%)
                </span>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  )
}
