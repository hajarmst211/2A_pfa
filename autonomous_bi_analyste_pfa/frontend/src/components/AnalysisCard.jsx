import { Lightbulb, AlertTriangle } from 'lucide-react'

export default function AnalysisCard({ analysis }) {
  if (!analysis || !analysis.summary) {
    return <p className="text-sm text-slate-500">No analysis available.</p>
  }

  return (
    <div className="space-y-4">
      <div className="bg-blue-50 rounded-lg p-4 border border-blue-100">
        <h4 className="text-xs font-semibold text-blue-700 uppercase tracking-wider mb-1.5">Summary</h4>
        <p className="text-sm text-slate-700 leading-relaxed">{analysis.summary}</p>
      </div>

      {analysis.key_insights?.length > 0 && (
        <div>
          <h4 className="text-xs font-semibold text-slate-600 uppercase tracking-wider mb-2 flex items-center gap-1.5">
            <Lightbulb size={13} className="text-amber-500" />
            Key Insights
          </h4>
          <ul className="space-y-1.5">
            {analysis.key_insights.map((insight, i) => (
              <li key={i} className="flex items-start gap-2 text-sm text-slate-700">
                <span className="text-blue-400 mt-0.5">&#x2022;</span>
                {insight}
              </li>
            ))}
          </ul>
        </div>
      )}

      {analysis.anomalies?.length > 0 && (
        <div>
          <h4 className="text-xs font-semibold text-slate-600 uppercase tracking-wider mb-2 flex items-center gap-1.5">
            <AlertTriangle size={13} className="text-amber-500" />
            Anomalies
          </h4>
          <ul className="space-y-1.5">
            {analysis.anomalies.map((anomaly, i) => (
              <li key={i} className="flex items-start gap-2 text-sm text-amber-700 bg-amber-50 rounded-lg p-2.5">
                <span>&#x26A0;</span>
                {anomaly}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}
