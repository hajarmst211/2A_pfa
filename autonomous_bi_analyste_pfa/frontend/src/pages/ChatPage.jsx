import { useState, useCallback, useRef } from 'react'
import { Sparkles, Brain, Database, LineChart, Lightbulb } from 'lucide-react'
import QueryInput from '../components/QueryInput.jsx'
import QueryStatus from '../components/QueryStatus.jsx'
import ResultTabs from '../components/ResultTabs.jsx'
import useAgentQuery from '../hooks/useAgentQuery.js'

export default function ChatPage() {
  const { phase, connectionState, progress, result, error, startTime, elapsed, steps, ask, executeSql } = useAgentQuery()
  const [queryId, setQueryId] = useState(null)
  const [editedSql, setEditedSql] = useState('')
  const lastQuestion = useRef('')

  const handleAsk = useCallback((question) => {
    lastQuestion.current = question
    setQueryId(null)
    setEditedSql('')
    ask(question, (res) => {
      setQueryId(res.query_id)
    })
  }, [ask])

  const handleRetry = useCallback(() => {
    if (lastQuestion.current) {
      handleAsk(lastQuestion.current)
    }
  }, [handleAsk])

  const handleSqlChange = useCallback((sql) => {
    setEditedSql(sql)
  }, [])

  const handleRunSql = useCallback((sql) => {
    const question = lastQuestion.current
    if (!sql || !question) return
    executeSql(sql, question, (res) => {
      setQueryId(res.query_id)
    })
  }, [executeSql])

  const showResults = result && (phase === 'done' || phase === 'running')

  return (
    <div className="max-w-4xl mx-auto px-6 py-8">
      <div className="bg-gradient-to-r from-blue-600 to-sky-500 rounded-2xl shadow-lg p-8 text-center text-white mb-8 relative overflow-hidden">
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_50%_50%,rgba(255,255,255,0.1)_0%,transparent_70%)]" />
        <div className="relative">
          <div className="flex items-center justify-center gap-2 mb-2">
            <Brain size={24} className="text-blue-200" />
            <h1 className="text-2xl font-bold">Autonomous BI Analyst</h1>
          </div>
          <p className="text-blue-100 text-sm max-w-lg mx-auto">
            Multi-agent system: Natural Language &rarr; SQL &rarr; Analysis &rarr; Strategy
          </p>
          <div className="mt-3 inline-flex items-center gap-4 text-[11px] text-blue-200/80 bg-white/10 rounded-full px-4 py-1.5">
            <span className="flex items-center gap-1"><Database size={12} />Olist E-commerce</span>
            <span className="flex items-center gap-1"><LineChart size={12} />Llama 3.3 70B</span>
            <span className="flex items-center gap-1"><Lightbulb size={12} />LangGraph + Groq</span>
          </div>
        </div>
      </div>

      <div className="mb-4">
        <QueryInput onAsk={handleAsk} disabled={phase === 'sending' || phase === 'running'} />
      </div>

      {phase !== 'idle' && (
        <div className="mb-4">
          <QueryStatus
            phase={phase}
            connectionState={connectionState}
            progress={progress}
            steps={steps}
            startTime={startTime}
            elapsed={elapsed}
            error={error}
            onRetry={handleRetry}
          />
        </div>
      )}

      {showResults && (
        <ResultTabs result={result} queryId={queryId} onSqlChange={handleSqlChange} onRunSql={handleRunSql} />
      )}

      {phase === 'idle' && (
        <div className="text-center py-16">
          <Sparkles size={40} className="mx-auto text-slate-300 mb-4" />
          <p className="text-slate-400 text-sm">Ask a business question to get started.</p>
          <p className="text-slate-300 text-xs mt-1">
            e.g., &ldquo;What is the total revenue per Brazilian state?&rdquo;
          </p>
        </div>
      )}
    </div>
  )
}
