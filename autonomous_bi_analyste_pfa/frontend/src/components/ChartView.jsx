import {
  BarChart, BarChart3, LineChart, PieChart, ScatterChart,
} from 'lucide-react'

export default function ChartView({ data, analysis }) {
  if (!data || !data.length || !analysis) {
    return <p className="text-sm text-slate-500">No data to visualize.</p>
  }

  const chartType = analysis.chart_type || 'bar'
  const xCol = analysis.chart_x
  const yCol = analysis.chart_y
  const title = analysis.chart_title || 'Results'

  if (!xCol || !yCol) {
    return (
      <div>
        <p className="text-sm text-slate-500 mb-2">Chart suggested by analyst.</p>
        <pre className="text-xs text-slate-400 bg-slate-50 rounded-lg p-3">
          {JSON.stringify(analysis, null, 2)}
        </pre>
      </div>
    )
  }

  const labels = data.map((r) => r[xCol])
  const values = data.map((r) => Number(r[yCol]) || 0)

  const maxVal = Math.max(...values, 1)
  const barHeight = 28

  const ChartIcon =
    chartType === 'line' ? LineChart
    : chartType === 'pie' ? PieChart
    : chartType === 'scatter' ? ScatterChart
    : BarChart3

  return (
    <div>
      <div className="flex items-center gap-2 mb-4">
        <ChartIcon size={16} className="text-blue-500" />
        <h3 className="text-sm font-semibold text-slate-700">{title}</h3>
      </div>

      {chartType === 'bar' && (
        <div className="space-y-1.5">
          {labels.map((label, i) => (
            <div key={i} className="flex items-center gap-3">
              <span className="text-xs text-slate-600 w-32 text-right truncate shrink-0" title={label}>
                {label}
              </span>
              <div className="flex-1 bg-slate-100 rounded-full h-5 overflow-hidden">
                <div
                  className="bg-blue-500 h-full rounded-full transition-all duration-500"
                  style={{ width: `${(values[i] / maxVal) * 100}%` }}
                />
              </div>
              <span className="text-xs font-medium text-slate-600 w-16 text-left">
                {values[i].toLocaleString()}
              </span>
            </div>
          ))}
        </div>
      )}

      {chartType === 'pie' && (
        <div className="flex flex-wrap gap-3">
          {labels.map((label, i) => {
            const colors = [
              'bg-blue-500', 'bg-sky-400', 'bg-cyan-400',
              'bg-indigo-400', 'bg-violet-400', 'bg-purple-400',
            ]
            const pct = ((values[i] / values.reduce((a, b) => a + b, 0)) * 100).toFixed(1)
            return (
              <div key={i} className="flex items-center gap-2 text-sm">
                <span className={`w-3 h-3 rounded-full ${colors[i % colors.length]}`} />
                <span className="text-slate-600">{label}</span>
                <span className="font-medium text-slate-800">{pct}%</span>
              </div>
            )
          })}
        </div>
      )}

      {chartType === 'line' && (
        <div className="relative h-48">
          <svg viewBox={`0 0 ${labels.length * 60} 200`} className="w-full h-full">
            <polyline
              fill="none"
              stroke="#3b82f6"
              strokeWidth="2"
              points={labels.map((_, i) => {
                const x = i * 60 + 30
                const y = 180 - (values[i] / maxVal) * 160
                return `${x},${y}`
              }).join(' ')}
            />
            {labels.map((_, i) => {
              const x = i * 60 + 30
              const y = 180 - (values[i] / maxVal) * 160
              return (
                <g key={i}>
                  <circle cx={x} cy={y} r="4" fill="#3b82f6" />
                  <text x={x} y={195} textAnchor="middle" className="text-[10px] fill-slate-500">
                    {String(labels[i]).slice(0, 8)}
                  </text>
                  <text x={x} y={y - 8} textAnchor="middle" className="text-[10px] fill-slate-600">
                    {values[i]}
                  </text>
                </g>
              )
            })}
          </svg>
        </div>
      )}

      {chartType === 'scatter' && (
        <div className="relative h-48">
          <svg viewBox="0 0 400 200" className="w-full h-full">
            {labels.map((_, i) => {
              const x = 30 + (values[i] / maxVal) * 340
              const y = 30 + Math.random() * 140
              const r = 4 + (values[i] / maxVal) * 12
              return (
                <g key={i}>
                  <circle cx={x} cy={y} r={r} fill="#3b82f6" fillOpacity="0.6" />
                  <text x={x} y={y + r + 10} textAnchor="middle" className="text-[9px] fill-slate-500">
                    {String(labels[i]).slice(0, 6)}
                  </text>
                </g>
              )
            })}
          </svg>
        </div>
      )}
    </div>
  )
}
