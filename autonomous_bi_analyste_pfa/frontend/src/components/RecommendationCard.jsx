export default function RecommendationCard({ strategy }) {
  if (!strategy?.recommendations?.length) {
    return <p className="text-sm text-slate-500">No recommendations available.</p>
  }

  const priorityConfig = {
    haute: { border: 'border-rose-400', bg: 'bg-rose-50', label: 'High', dot: 'bg-rose-500' },
    moyenne: { border: 'border-amber-400', bg: 'bg-amber-50', label: 'Medium', dot: 'bg-amber-500' },
    faible: { border: 'border-emerald-400', bg: 'bg-emerald-50', label: 'Low', dot: 'bg-emerald-500' },
    high: { border: 'border-rose-400', bg: 'bg-rose-50', label: 'High', dot: 'bg-rose-500' },
    medium: { border: 'border-amber-400', bg: 'bg-amber-50', label: 'Medium', dot: 'bg-amber-500' },
    low: { border: 'border-emerald-400', bg: 'bg-emerald-50', label: 'Low', dot: 'bg-emerald-500' },
  }

  return (
    <div className="space-y-3">
      {strategy.recommendations.map((rec, i) => {
        const p = priorityConfig[rec.priority] || priorityConfig.moyenne
        return (
          <div key={i} className={`border-l-4 ${p.border} ${p.bg} rounded-lg p-4`}>
            <div className="flex items-start gap-3">
              <div className={`w-2.5 h-2.5 rounded-full ${p.dot} mt-1.5 shrink-0`} />
              <div className="flex-1 min-w-0">
                <h4 className="text-sm font-semibold text-slate-800">{rec.title}</h4>
                <p className="text-sm text-slate-600 mt-1 leading-relaxed">{rec.detail}</p>
                <span className={`inline-block mt-2 text-[11px] font-medium px-2 py-0.5 rounded-full ${
                  p.priority === 'haute' || p.priority === 'high' ? 'bg-rose-200 text-rose-800'
                  : p.priority === 'moyenne' || p.priority === 'medium' ? 'bg-amber-200 text-amber-800'
                  : 'bg-emerald-200 text-emerald-800'
                }`}>
                  {p.label} Priority
                </span>
              </div>
            </div>
          </div>
        )
      })}
    </div>
  )
}
