import { useState, useEffect } from 'react'
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  LineChart, Line, PieChart, Pie, Cell,
} from 'recharts'
import { Download } from 'lucide-react'

const COLORS = ['#2563eb', '#0ea5e9', '#06b6d4', '#6366f1', '#8b5cf6', '#a855f7']

function MetricCard({ emoji, label, value }) {
  return (
    <div className="bg-gradient-to-br from-blue-600 to-sky-500 rounded-xl shadow-md p-4 text-center text-white">
      <div className="text-2xl mb-1">{emoji}</div>
      <div className="text-2xl font-bold">{value}</div>
      <div className="text-[11px] text-blue-100 uppercase tracking-wider mt-0.5">{label}</div>
    </div>
  )
}

function StatCard({ value, label }) {
  return (
    <div className="bg-white rounded-lg shadow-sm border border-slate-200 p-4 text-center">
      <div className="text-xl font-bold text-blue-600">{value}</div>
      <div className="text-[11px] text-slate-500 uppercase tracking-wider mt-0.5">{label}</div>
    </div>
  )
}

export default function DashboardPage() {
  const [metrics, setMetrics] = useState(null)
  const [queries, setQueries] = useState([])

  useEffect(() => {
    fetch('/api/metrics')
      .then(r => r.json())
      .then(setMetrics)
      .catch(() => {})

    fetch('/api/queries?limit=100')
      .then(r => r.json())
      .then(setQueries)
      .catch(() => {})
  }, [])

  if (!metrics) {
    return (
      <div className="max-w-6xl mx-auto px-6 py-8">
        <p className="text-slate-500">Loading metrics...</p>
      </div>
    )
  }

  return (
    <div className="max-w-6xl mx-auto px-6 py-8">
      <h1 className="text-xl font-bold text-slate-800 mb-1">Evaluation Dashboard</h1>
      <p className="text-sm text-slate-500 mb-6">Monitor system performance, user ratings, and usage metrics.</p>

      <div className="grid grid-cols-5 gap-4 mb-6">
        <MetricCard emoji="📊" label="Total Queries" value={metrics.total_queries} />
        <MetricCard emoji="✅" label="Valid SQL" value={`${metrics.valid_rate}%`} />
        <MetricCard emoji="⭐" label="Avg Rating" value={`${metrics.avg_rating} / 5`} />
        <MetricCard emoji="🔄" label="Avg Attempts" value={metrics.avg_attempts} />
        <MetricCard emoji="⚡" label="Avg Response" value={`${metrics.avg_response_time_ms} ms`} />
      </div>

      <div className="grid grid-cols-2 gap-6 mb-6">
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-5">
          <h3 className="text-sm font-semibold text-slate-700 mb-4">Validity Overview</h3>
          <div className="flex items-center justify-center h-48">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={[
                    { name: 'Valid', value: metrics.valid_queries },
                    { name: 'Invalid', value: metrics.invalid_queries },
                  ]}
                  cx="50%"
                  cy="50%"
                  innerRadius={50}
                  outerRadius={80}
                  dataKey="value"
                >
                  <Cell fill="#10b981" />
                  <Cell fill="#f43f5e" />
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-5">
          <h3 className="text-sm font-semibold text-slate-700 mb-4">Rating Distribution</h3>
          <div className="flex items-center justify-center h-48">
            {Object.keys(metrics.rating_distribution).length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={Object.entries(metrics.rating_distribution).map(([k, v]) => ({
                    rating: `${'★'.repeat(Number(k))}${'☆'.repeat(5 - Number(k))}`,
                    count: v,
                  }))}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                  <XAxis dataKey="rating" tick={{ fontSize: 11 }} />
                  <YAxis tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="count" fill="#2563eb" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <p className="text-slate-400 text-sm">No ratings yet.</p>
            )}
          </div>
        </div>
      </div>

      <div className="grid grid-cols-3 gap-4 mb-6">
        <StatCard value={`${metrics.avg_response_time_ms} ms`} label="Overall Avg Response" />
        <StatCard value={metrics.avg_rating} label="Average Rating" />
        <StatCard value={metrics.total_execution_rows} label="Total Rows Returned" />
      </div>

      <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-5 mb-8">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-sm font-semibold text-slate-700">Query History</h3>
          {queries.length > 0 && (
            <button
              onClick={() => {
                const csv = [
                  ['Time', 'Question', 'Valid', 'Attempts', 'Rows', 'Response (ms)', 'Rating', 'Feedback'].join(','),
                  ...queries.map(q =>
                    [
                      q.timestamp,
                      `"${(q.question || '').replace(/"/g, '""')}"`,
                      q.is_valid ? 'Yes' : 'No',
                      q.attempts,
                      q.execution_rows,
                      q.response_time_ms,
                      q.rating || '',
                      `"${(q.feedback || '').replace(/"/g, '""')}"`,
                    ].join(',')
                  ),
                ].join('\n')
                const blob = new Blob([csv], { type: 'text/csv' })
                const url = URL.createObjectURL(blob)
                const a = document.createElement('a')
                a.href = url
                a.download = 'bi_metrics_export.csv'
                a.click()
                URL.revokeObjectURL(url)
              }}
              className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-blue-600 bg-blue-50 rounded-lg hover:bg-blue-100 transition-colors cursor-pointer"
            >
              <Download size={13} />
              CSV
            </button>
          )}
        </div>

        {queries.length > 0 ? (
          <div className="overflow-x-auto rounded-lg border border-slate-200">
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-slate-50 border-b border-slate-200">
                  <th className="px-3 py-2 text-left text-xs font-semibold text-slate-600 uppercase">Time</th>
                  <th className="px-3 py-2 text-left text-xs font-semibold text-slate-600 uppercase">Question</th>
                  <th className="px-3 py-2 text-center text-xs font-semibold text-slate-600 uppercase">Valid</th>
                  <th className="px-3 py-2 text-center text-xs font-semibold text-slate-600 uppercase">Attempts</th>
                  <th className="px-3 py-2 text-center text-xs font-semibold text-slate-600 uppercase">Rows</th>
                  <th className="px-3 py-2 text-center text-xs font-semibold text-slate-600 uppercase">Time (ms)</th>
                  <th className="px-3 py-2 text-center text-xs font-semibold text-slate-600 uppercase">Rating</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {queries.map((q, i) => (
                  <tr key={i} className="hover:bg-sky-50/50">
                    <td className="px-3 py-2 text-xs text-slate-500 whitespace-nowrap">
                      {q.timestamp ? new Date(q.timestamp).toLocaleDateString() : '—'}
                    </td>
                    <td className="px-3 py-2 text-slate-700 max-w-xs truncate">{q.question || '—'}</td>
                    <td className="px-3 py-2 text-center">{q.is_valid ? '✅' : '❌'}</td>
                    <td className="px-3 py-2 text-center text-slate-600">{q.attempts}</td>
                    <td className="px-3 py-2 text-center text-slate-600">{q.execution_rows}</td>
                    <td className="px-3 py-2 text-center text-slate-600">{q.response_time_ms ?? '—'}</td>
                    <td className="px-3 py-2 text-center">
                      {q.rating ? '★'.repeat(q.rating) + '☆'.repeat(5 - q.rating) : '—'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="text-sm text-slate-400 py-8 text-center">No queries recorded yet.</p>
        )}
      </div>
    </div>
  )
}
