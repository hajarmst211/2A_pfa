import { useState, useEffect, useRef } from 'react'
import {
  Loader2, Send, CheckCircle2, Circle, XCircle,
  Wifi, WifiOff,
} from 'lucide-react'

function formatTime(sec) {
  const m = Math.floor(sec / 60)
  const s = sec % 60
  return `${m}:${String(s).padStart(2, '0')}`
}

const CONN_INDICATOR = {
  connected:    { icon: Wifi,    color: 'text-emerald-500', label: 'Connected' },
  connecting:  { icon: Loader2,  color: 'text-amber-500',  label: 'Connecting...' },
  disconnected: { icon: WifiOff, color: 'text-slate-400',  label: 'Disconnected' },
}

const STEP_ICONS = {
  completed: CheckCircle2,
  started:   Loader2,
  pending:   Circle,
}

const STEP_COLORS = {
  completed: 'text-emerald-500',
  started:   'text-blue-500',
  pending:   'text-slate-300',
}

function ElapsedTime({ startTime }) {
  const [elapsed, setElapsed] = useState(0)
  const intervalRef = useRef(null)

  useEffect(() => {
    if (!startTime) {
      setElapsed(0)
      return
    }
    setElapsed(Math.floor((Date.now() - startTime) / 1000))
    intervalRef.current = setInterval(() => {
      setElapsed(Math.floor((Date.now() - startTime) / 1000))
    }, 1000)
    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current)
    }
  }, [startTime])

  if (!startTime) return null
  return <span className="text-xs text-slate-400 tabular-nums">{formatTime(elapsed)}</span>
}

export default function QueryStatus({
  phase,
  connectionState,
  progress,
  steps,
  startTime,
  error,
  onRetry,
}) {
  if (phase === 'idle') return null

  const conn = CONN_INDICATOR[connectionState] || CONN_INDICATOR.disconnected
  const ConnIcon = conn.icon

  const completedCount = progress.filter(p => p.status === 'completed').length
  const totalSteps = steps.length
  const pct = Math.round((completedCount / totalSteps) * 100)

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">

      {phase === 'sending' && (
        <div className="p-5">
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center gap-2.5">
              <div className="w-8 h-8 rounded-lg bg-blue-100 flex items-center justify-center">
                <Send size={16} className="text-blue-600" />
              </div>
              <div>
                <p className="text-sm font-semibold text-slate-800">Sending request...</p>
                <p className="text-xs text-slate-500">Waiting for server response</p>
              </div>
            </div>
            <div className="flex items-center gap-3">
              <div className="flex items-center gap-1.5">
                <ConnIcon size={12} className={`${conn.color} ${connectionState === 'connecting' ? 'animate-spin' : ''}`} />
                <span className={`text-xs ${conn.color}`}>{conn.label}</span>
              </div>
              <ElapsedTime startTime={startTime} />
            </div>
          </div>
          <div className="flex gap-1">
            {[0, 1, 2].map((i) => (
              <div
                key={i}
                className="flex-1 h-1.5 rounded-full bg-blue-200 animate-pulse"
                style={{ animationDelay: `${i * 0.2}s` }}
              />
            ))}
          </div>
        </div>
      )}

      {phase === 'running' && (
        <div className="p-5">
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center gap-2.5">
              <div className="w-8 h-8 rounded-lg bg-blue-100 flex items-center justify-center">
                <Loader2 size={16} className="text-blue-600 animate-spin" />
              </div>
              <div>
                <p className="text-sm font-semibold text-slate-800">Processing...</p>
                <p className="text-xs text-slate-500">{completedCount} of {totalSteps} steps done</p>
              </div>
            </div>
            <div className="flex items-center gap-3">
              <div className="flex items-center gap-1.5">
                <ConnIcon size={12} className={conn.color} />
                <span className={`text-xs ${conn.color}`}>{conn.label}</span>
              </div>
              <ElapsedTime startTime={startTime} />
            </div>
          </div>

          <div className="space-y-1.5 mb-3">
            {steps.map((step) => {
              const p = progress.find(x => x.key === step.key)
              const status = p?.status || 'pending'
              const Icon = STEP_ICONS[status] || Circle
              const color = STEP_COLORS[status] || 'text-slate-300'
              const isActive = status === 'started'

              return (
                <div key={step.key} className="flex items-center gap-2.5">
                  <Icon
                    size={14}
                    className={`${color} shrink-0 ${isActive ? 'animate-spin' : ''}`}
                  />
                  <span className={`text-xs ${isActive ? 'font-semibold text-slate-800' : 'text-slate-500'}`}>
                    {step.label}
                  </span>
                  {isActive && (
                    <span className="text-[11px] text-slate-400 ml-auto animate-pulse">
                      {p?.detail || 'Working...'}
                    </span>
                  )}
                </div>
              )
            })}
          </div>

          <div className="w-full bg-slate-100 rounded-full h-1.5 overflow-hidden">
            <div
              className="h-full bg-blue-500 rounded-full transition-all duration-500 ease-out"
              style={{ width: `${pct}%` }}
            />
          </div>
        </div>
      )}

      {phase === 'error' && (
        <div className="p-5">
          <div className="flex items-center gap-2.5 mb-3">
            <div className="w-8 h-8 rounded-lg bg-rose-100 flex items-center justify-center">
              <XCircle size={16} className="text-rose-500" />
            </div>
            <div>
              <p className="text-sm font-semibold text-rose-700">Something went wrong</p>
              <p className="text-xs text-rose-500">{error || 'An unexpected error occurred.'}</p>
            </div>
          </div>
          {onRetry && (
            <button
              onClick={onRetry}
              className="flex items-center gap-1.5 px-4 py-2 bg-rose-600 hover:bg-rose-700 text-white text-sm font-medium rounded-lg transition-colors cursor-pointer"
            >
              <Loader2 size={14} />
              Try Again
            </button>
          )}
        </div>
      )}

      {phase === 'done' && (
        <div className="p-5 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-emerald-100 flex items-center justify-center">
              <CheckCircle2 size={16} className="text-emerald-600" />
            </div>
            <div>
              <p className="text-sm font-semibold text-emerald-700">Complete!</p>
              <p className="text-xs text-emerald-500">{totalSteps} steps completed</p>
            </div>
          </div>
          <ElapsedTime startTime={startTime} />
        </div>
      )}

    </div>
  )
}
