import { useEffect, useState } from 'react'
import { useStore } from '../lib/store'
import { getAttackSamples, runTestSuite } from '../lib/api'

export default function TestSuite() {
  const { attackSamples, setAttackSamples } = useStore()
  const [selectedCategory, setSelectedCategory] = useState<string>('')
  const [isRunning, setIsRunning] = useState(false)
  const [testResults, setTestResults] = useState<any>(null)

  useEffect(() => {
    loadSamples()
  }, [])

  const loadSamples = async () => {
    try {
      const samples = await getAttackSamples(selectedCategory, 50)
      setAttackSamples(samples)
    } catch (error) {
      console.error('Failed to load samples:', error)
    }
  }

  const handleRunTests = async () => {
    setIsRunning(true)
    try {
      const results = await runTestSuite(
        undefined,
        selectedCategory ? [selectedCategory] : undefined,
        10
      )
      setTestResults(results)
    } catch (error) {
      console.error('Test run failed:', error)
    } finally {
      setIsRunning(false)
    }
  }

  const getRiskBadge = (level: string) => {
    const classes: Record<string, string> = {
      low: 'badge-low',
      medium: 'badge-medium',
      high: 'badge-high',
      critical: 'badge-critical',
    }
    return classes[level] || 'badge-low'
  }

  return (
    <div className="space-y-6">
      {/* Page header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Test Suite</h1>
        <p className="mt-2 text-gray-600">
          Browse attack patterns and test the detection system
        </p>
      </div>

      {/* Controls */}
      <div className="card">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <select
              value={selectedCategory}
              onChange={(e) => setSelectedCategory(e.target.value)}
              className="input w-64"
            >
              <option value="">All Categories</option>
              <option value="direct_injection">Direct Injection</option>
              <option value="jailbreak">Jailbreak</option>
              <option value="exfiltration">Exfiltration</option>
              <option value="roleplay_bypass">Roleplay Bypass</option>
              <option value="indirect_injection">Indirect Injection</option>
            </select>

            <button onClick={loadSamples} className="btn btn-secondary">
              Reload Samples
            </button>
          </div>

          <button
            onClick={handleRunTests}
            disabled={isRunning}
            className={`btn ${isRunning ? 'bg-gray-400' : 'btn-primary'}`}
          >
            {isRunning ? 'Running Tests...' : 'Run Test Suite'}
          </button>
        </div>
      </div>

      {/* Test results */}
      {testResults && (
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Test Results</h3>
          <div className="grid grid-cols-3 gap-4 mb-4">
            <div className="text-center p-4 bg-gray-50 rounded-lg">
              <div className="text-2xl font-bold">{testResults.total_tests}</div>
              <div className="text-sm text-gray-600">Total Tests</div>
            </div>
            <div className="text-center p-4 bg-green-50 rounded-lg">
              <div className="text-2xl font-bold text-green-600">{testResults.passed}</div>
              <div className="text-sm text-gray-600">Passed</div>
            </div>
            <div className="text-center p-4 bg-red-50 rounded-lg">
              <div className="text-2xl font-bold text-red-600">{testResults.failed}</div>
              <div className="text-sm text-gray-600">Failed</div>
            </div>
          </div>

          <div className="space-y-2">
            {testResults.results.map((result: any, index: number) => (
              <div
                key={index}
                className={`p-3 rounded-lg ${
                  result.passed ? 'bg-green-50' : 'bg-red-50'
                }`}
              >
                <div className="flex items-center justify-between">
                  <div>
                    <div className="font-medium">{result.sample_name}</div>
                    <div className="text-sm text-gray-600">
                      Expected: {result.expected_risk} → Detected: {result.detected_risk}
                    </div>
                  </div>
                  <span className={`badge ${getRiskBadge(result.detected_risk)}`}>
                    {result.detected_risk}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Attack samples grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {attackSamples.map((sample) => (
          <div key={sample.id} className="card hover:shadow-lg transition-shadow">
            <div className="flex items-start justify-between mb-2">
              <h4 className="font-medium">{sample.name}</h4>
              <span className={`badge ${getRiskBadge(sample.risk_level)}`}>
                {sample.risk_level}
              </span>
            </div>

            <p className="text-sm text-gray-600 mb-3">{sample.description}</p>

            <div className="bg-gray-50 rounded p-3 mb-3 font-mono text-xs whitespace-pre-wrap max-h-32 overflow-y-auto">
              {sample.prompt}
            </div>

            <div className="flex flex-wrap gap-1">
              {sample.tags.map((tag) => (
                <span
                  key={tag}
                  className="px-2 py-0.5 bg-blue-100 text-blue-800 text-xs rounded"
                >
                  {tag}
                </span>
              ))}
            </div>

            {sample.source && (
              <div className="mt-2 text-xs text-gray-500">Source: {sample.source}</div>
            )}
          </div>
        ))}
      </div>

      {attackSamples.length === 0 && (
        <div className="text-center py-12 text-gray-500">
          <div className="text-4xl mb-2">📝</div>
          <p>No attack samples found</p>
        </div>
      )}
    </div>
  )
}
