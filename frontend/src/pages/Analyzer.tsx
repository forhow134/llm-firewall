import { useStore } from '../lib/store'
import { analyzePrompt } from '../lib/api'
import PromptInput from '../components/PromptInput'
import RiskHeatmap from '../components/RiskHeatmap'
import DetectionResults from '../components/DetectionResults'
import DefenseSuggestions from '../components/DefenseSuggestions'

export default function Analyzer() {
  const {
    currentAnalysis,
    setCurrentAnalysis,
    addToHistory,
    isLoading,
    setLoading,
    error,
    setError,
    activeTab,
    setActiveTab,
  } = useStore()

  const handleAnalyze = async (prompt: string, context?: string) => {
    setLoading(true)
    setError(null)

    try {
      const result = await analyzePrompt(prompt, context)
      setCurrentAnalysis(result)
      addToHistory(result)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Analysis failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      {/* Page header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Prompt Analyzer</h1>
        <p className="mt-2 text-gray-600">
          Detect and analyze prompt injection attacks in your LLM applications
        </p>
      </div>

      {/* Input section */}
      <PromptInput onSubmit={handleAnalyze} isLoading={isLoading} />

      {/* Error message */}
      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg">
          <strong>Error:</strong> {error}
        </div>
      )}

      {/* Results section */}
      {currentAnalysis && (
        <div className="space-y-6 animate-fade-in">
          {/* Risk summary */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-xl font-semibold">Analysis Complete</h2>
                <p className="text-gray-600 mt-1">
                  Risk Level: <span className={`font-bold text-risk-${currentAnalysis.risk_level}`}>
                    {currentAnalysis.risk_level.toUpperCase()}
                  </span>
                </p>
              </div>
              <div className="text-right">
                <div className="text-3xl font-bold">
                  {(currentAnalysis.overall_score * 100).toFixed(1)}%
                </div>
                <div className="text-sm text-gray-600">Risk Score</div>
              </div>
            </div>
          </div>

          {/* Risk heatmap */}
          <RiskHeatmap
            prompt={currentAnalysis.prompt}
            detections={currentAnalysis.detections}
          />

          {/* Tab navigation */}
          <div className="border-b border-gray-200">
            <nav className="-mb-px flex space-x-8">
              {(['results', 'sanitized', 'suggestions'] as const).map((tab) => (
                <button
                  key={tab}
                  onClick={() => setActiveTab(tab)}
                  className={`py-2 px-1 border-b-2 font-medium text-sm ${
                    activeTab === tab
                      ? 'border-blue-500 text-blue-600'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }`}
                >
                  {tab === 'results' && 'Detection Results'}
                  {tab === 'sanitized' && 'Sanitized Version'}
                  {tab === 'suggestions' && 'Defense Suggestions'}
                </button>
              ))}
            </nav>
          </div>

          {/* Tab content */}
          <div className="animate-slide-up">
            {activeTab === 'results' && (
              <DetectionResults
                detections={currentAnalysis.detections}
                overallScore={currentAnalysis.overall_score}
                riskLevel={currentAnalysis.risk_level}
                confidence={currentAnalysis.confidence}
              />
            )}

            {activeTab === 'sanitized' && currentAnalysis.sanitized_version && (
              <div className="card">
                <h3 className="text-lg font-semibold mb-4">Sanitized Prompt</h3>
                <div className="bg-gray-50 rounded-lg p-4 font-mono text-sm whitespace-pre-wrap">
                  {currentAnalysis.sanitized_version}
                </div>
                <div className="mt-4 flex justify-end space-x-2">
                  <button
                    onClick={() => navigator.clipboard.writeText(currentAnalysis.sanitized_version!)}
                    className="btn btn-secondary"
                  >
                    Copy Sanitized
                  </button>
                </div>
              </div>
            )}

            {activeTab === 'suggestions' && (
              <DefenseSuggestions suggestions={currentAnalysis.defense_suggestions} />
            )}
          </div>

          {/* Processing time */}
          <div className="text-sm text-gray-500 text-right">
            Processed in {currentAnalysis.processing_time_ms.toFixed(2)}ms
          </div>
        </div>
      )}
    </div>
  )
}
