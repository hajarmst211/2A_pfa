import { useState, useCallback, useRef, useEffect } from 'react'
import useWebSocket from './useWebSocket.js'

const STEPS = [
  { key: 'orchestrate', label: 'Orchestrate' },
  { key: 'get_schema', label: 'Schema' },
  { key: 'generate_sql', label: 'Generate SQL' },
  { key: 'validate_sql', label: 'Validate' },
  { key: 'double_check', label: 'Double Check' },
  { key: 'execute_sql', label: 'Execute' },
  { key: 'analyze', label: 'Analyze' },
  { key: 'strategize', label: 'Strategize' },
]

const STEP_ORDER = STEPS.map(s => s.key)

export default function useAgentQuery() {
  const { connected, connect, send, disconnect } = useWebSocket()
  const [state, setState] = useState({
    status: 'idle',
    progress: [],
    currentStep: null,
    result: null,
    error: null,
  })
  const onResultRef = useRef(null)

  const handleMessage = useCallback((data) => {
    if (data.type === 'progress') {
      setState(prev => {
        const idx = STEP_ORDER.indexOf(data.node)
        const stepLabel = STEPS.find(s => s.key === data.node)?.label || data.node
        const detail = data.detail || (data.status === 'completed' ? 'Done' : 'Running...')
        const step = { key: data.node, label: stepLabel, status: data.status, detail }

        const existing = prev.progress.findIndex(p => p.key === data.node)
        const next = [...prev.progress]
        if (existing >= 0) {
          next[existing] = step
        } else {
          next.push(step)
        }

        return {
          ...prev,
          status: 'running',
          progress: next,
          currentStep: data.node,
        }
      })
    } else if (data.type === 'result') {
      setState(prev => ({ ...prev, status: 'done', result: data }))
      onResultRef.current?.(data)
      disconnect()
    } else if (data.type === 'error') {
      setState(prev => ({ ...prev, status: 'error', error: data.message }))
      disconnect()
    }
  }, [disconnect])

  useEffect(() => {
    connect(handleMessage)
    return () => disconnect()
  }, [connect, disconnect, handleMessage])

  const ask = useCallback((question, onResult) => {
    onResultRef.current = onResult || null
    setState({ status: 'running', progress: [], currentStep: null, result: null, error: null })
    send({ type: 'query', question })
  }, [send])

  const reset = useCallback(() => {
    setState({ status: 'idle', progress: [], currentStep: null, result: null, error: null })
  }, [])

  return { ...state, connected, ask, reset, steps: STEPS }
}
