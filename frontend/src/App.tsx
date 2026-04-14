import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom'
import Analyzer from './pages/Analyzer'
import TestSuite from './pages/TestSuite'

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-gray-50">
        {/* Header */}
        <header className="bg-white shadow">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex justify-between items-center py-4">
              <Link to="/" className="flex items-center space-x-2">
                <span className="text-2xl">🛡️</span>
                <h1 className="text-xl font-bold text-gray-900">LLM-Firewall</h1>
              </Link>
              <nav className="flex space-x-4">
                <Link
                  to="/"
                  className="px-3 py-2 rounded-md text-sm font-medium text-gray-700 hover:text-gray-900 hover:bg-gray-100"
                >
                  Analyzer
                </Link>
                <Link
                  to="/test-suite"
                  className="px-3 py-2 rounded-md text-sm font-medium text-gray-700 hover:text-gray-900 hover:bg-gray-100"
                >
                  Test Suite
                </Link>
              </nav>
            </div>
          </div>
        </header>

        {/* Main Content */}
        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <Routes>
            <Route path="/" element={<Analyzer />} />
            <Route path="/test-suite" element={<TestSuite />} />
          </Routes>
        </main>

        {/* Footer */}
        <footer className="bg-white border-t">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
            <p className="text-center text-sm text-gray-500">
              LLM-Firewall - Prompt Injection Detection and Defense System
            </p>
          </div>
        </footer>
      </div>
    </Router>
  )
}

export default App
