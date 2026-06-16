import { useState, useCallback, useRef, useEffect } from 'react'
import useWebSocket from './useWebSocket.js'

const STEPS = [
  { key: 'orchestrate',  label: 'Understanding question' },
  { key: 'get_schema',   label: 'Reading database schema' },
  { key: 'generate_sql', label: 'Generating SQL query' },
  { key: 'validate_sql', label: 'Validating SQL' },
  { key: 'double_check', label: 'Double-checking query' },
  { key: 'execute_sql',  label: 'Running query' },
  { key: 'analyze',      label: 'Analyzing results' },
  { key: 'strategize',   label: 'Formulating recommendations' },
]

const STEP_ORDER = STEPS.map(s => s.key)

export default function useAgentQuery() {
  const { connectionState, connect, send, disconnect } = useWebSocket()
  const [state, setState] = useState({
    phase: 'idle',
    progress: [],
    result: null,
    error: null,
    startTime: null,
  })
  const [elapsed, setElapsed] = useState(0)
  const timerRef = useRef(null)
  const onResultRef = useRef(null)
  const progressRef = useRef([])

  const clearTimer = useCallback(() => {
    if (timerRef.current) {
      clearInterval(timerRef.current)
      timerRef.current = null
    }
  }, [])

  const startTimer = useCallback((start) => {
    clearTimer()
    setElapsed(0)
    timerRef.current = setInterval(() => {
      setElapsed(Math.floor((Date.now() - start) / 1000))
    }, 1000)
  }, [clearTimer])

  const handleMessage = useCallback((data) => {
    if (data.type === 'progress') {
      progressRef.current = progressRef.current.filter(p => p.key !== data.node)
      const step = {
        key: data.node,
        label: STEPS.find(s => s.key === data.node)?.label || data.node,
        status: data.status,
        detail: data.detail,
      }
      progressRef.current = [...progressRef.current, step]

      setState(prev => ({
        ...prev,
        phase: 'running',
        progress: progressRef.current,
      }))
    } else if (data.type === 'result') {
      clearTimer()
      setState(prev => ({ ...prev, phase: 'done', result: data, progress: progressRef.current }))
      onResultRef.current?.(data)
    } else if (data.type === 'error') {
      clearTimer()
      setState(prev => ({ ...prev, phase: 'error', error: data.message }))
    }
  }, [clearTimer])

  useEffect(() => {
    connect(handleMessage)
    return () => {
      disconnect()
      clearTimer()
    }
  }, [connect, disconnect, handleMessage, clearTimer])

  useEffect(() => {
    if (state.phase === 'sending' && connectionState === 'disconnected') {
      const timer = setTimeout(() => {
        setState(prev => {
          if (prev.phase === 'sending') {
            return { ...prev, phase: 'error', error: 'Could not connect to the server.' }
          }
          return prev
        })
      }, 8000)
      return () => clearTimeout(timer)
    }
  }, [state.phase, connectionState])

  const ask = useCallback((question, onResult) => {
    onResultRef.current = onResult || null
    progressRef.current = []
    clearTimer()
    const now = Date.now()
    startTimer(now)
    setState({
      phase: 'sending',
      progress: [],
      result: null,
      error: null,
      startTime: now,
    })
    setElapsed(0)
    
    if (connectionState === 'disconnected') {
      connect(handleMessage)
    }
    
    send({ type: 'query', question })
  }, [send, clearTimer, startTimer, connectionState, connect, handleMessage])

  const executeSql = useCallback((sql, question, onResult) => {
    onResultRef.current = onResult || null
    progressRef.current = []
    clearTimer()
    const now = Date.now()
    startTimer(now)
    setState({
      phase: 'sending',
      progress: [],
      result: null,
      error: null,
      startTime: now,
    })
    setElapsed(0)
    
    if (connectionState === 'disconnected') {
      connect(handleMessage)
    }
    
    send({ type: 'execute_sql', sql, question })
  }, [send, clearTimer, startTimer, connectionState, connect, handleMessage])

  const reset = useCallback(() => {
    clearTimer()
    setElapsed(0)
    progressRef.current = []
    setState({ phase: 'idle', progress: [], result: null, error: null, startTime: null })
  }, [clearTimer])

  return {
    ...state,
    elapsed,
    connectionState,
    ask,
    executeSql,
    reset,
    steps: STEPS,
  }
}
