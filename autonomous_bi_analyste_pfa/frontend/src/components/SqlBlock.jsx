import { AlertCircle, CheckCircle2 } from 'lucide-react'

export default function SqlBlock({ sql, attempts, valid }) {
  if (!sql) {
    return <p className="text-sm text-slate-500">No SQL query was generated.</p>
  }

  return (
    <div>
      <div className="flex items-center gap-2 mb-3">
        {valid ? (
          <CheckCircle2 size={16} className="text-emerald-500" />
        ) : (
          <AlertCircle size={16} className="text-amber-500" />
        )}
        <span className="text-xs font-medium text-slate-500">
          {valid ? 'Valid SQL' : 'Invalid SQL'}
          {attempts > 0 && ` · ${attempts} attempt${attempts > 1 ? 's' : ''}`}
        </span>
      </div>
      <pre className="bg-slate-950 text-slate-200 text-sm rounded-lg p-4 overflow-x-auto font-mono leading-relaxed">
        <code>{sql}</code>
      </pre>
    </div>
  )
}
