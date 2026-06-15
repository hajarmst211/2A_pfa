import { CheckCircle2, Loader2, Circle } from 'lucide-react'

const STEP_ICONS = {
  completed: CheckCircle2,
  running: Loader2,
  pending: Circle,
}

const STEP_COLORS = {
  completed: 'text-emerald-500',
  running: 'text-blue-500',
  pending: 'text-slate-300',
}

export default function AgentProgress({ progress, steps }) {
  if (!progress.length) return null

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-4">
      <div className="flex items-center gap-6 flex-wrap">
        {steps.map((step) => {
          const p = progress.find(x => x.key === step.key)
          const status = p?.status || 'pending'
          const Icon = STEP_ICONS[status]
          const color = STEP_COLORS[status]
          const isActive = status === 'running'

          return (
            <div key={step.key} className="flex items-center gap-2">
              <Icon
                size={16}
                className={`${color} ${isActive ? 'animate-spin' : ''}`}
              />
              <span className={`text-xs font-medium ${color}`}>
                {step.label}
              </span>
            </div>
          )
        })}
      </div>
    </div>
  )
}
