import { Table2 } from 'lucide-react'

export default function DataTable({ data }) {
  if (!data || !data.length) {
    return <p className="text-sm text-slate-500">No data returned.</p>
  }

  const cols = Object.keys(data[0])

  return (
    <div>
      <div className="flex items-center gap-2 mb-3">
        <Table2 size={15} className="text-slate-400" />
        <span className="text-xs text-slate-500">
          {data.length} row{data.length !== 1 ? 's' : ''} returned
        </span>
      </div>
      <div className="overflow-x-auto rounded-lg border border-slate-200">
        <table className="w-full text-sm">
          <thead>
            <tr className="bg-slate-50 border-b border-slate-200">
              {cols.map((col) => (
                <th key={col} className="px-4 py-2.5 text-left text-xs font-semibold text-slate-600 uppercase tracking-wider">
                  {col}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {data.map((row, i) => (
              <tr key={i} className="hover:bg-sky-50/50">
                {cols.map((col) => (
                  <td key={col} className="px-4 py-2 text-slate-700 whitespace-nowrap">
                    {row[col] ?? '—'}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
