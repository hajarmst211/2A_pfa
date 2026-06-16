import { useState, useEffect } from 'react'
import { Code2, Table2, BarChart3, ScrollText, Lightbulb } from 'lucide-react'
import SqlBlock from './SqlBlock.jsx'
import DataTable from './DataTable.jsx'
import ChartView from './ChartView.jsx'
import AnalysisCard from './AnalysisCard.jsx'
import RecommendationCard from './RecommendationCard.jsx'
import RatingWidget from './RatingWidget.jsx'

const TABS = [
  { key: 'sql', label: 'SQL', icon: Code2 },
  { key: 'data', label: 'Data', icon: Table2 },
  { key: 'chart', label: 'Visualization', icon: BarChart3 },
  { key: 'analysis', label: 'Analysis', icon: ScrollText },
  { key: 'strategy', label: 'Recommendations', icon: Lightbulb },
]

export default function ResultTabs({ result, queryId, onSqlChange, onRunSql }) {
  const [active, setActive] = useState('sql')
  const [editedSql, setEditedSql] = useState('')

  useEffect(() => {
    setEditedSql('')
  }, [result?.sql, result?.data])

  if (!result) return null

  const { sql, data, analysis, strategy, valid, attempts } = result

  const displaySql = editedSql || sql

  const handleSqlChange = (newSql) => {
    setEditedSql(newSql)
    onSqlChange?.(newSql)
  }

  const handleRunSql = (newSql) => {
    setActive('sql')
    onRunSql?.(newSql)
  }

  return (
    <div>
      <div className="flex gap-1 bg-slate-100/80 p-1 rounded-xl mb-4">
        {TABS.map((tab) => {
          const Icon = tab.icon
          const isActive = active === tab.key
          return (
            <button
              key={tab.key}
              onClick={() => setActive(tab.key)}
              className={`flex items-center gap-2 px-3.5 py-2 text-sm font-medium rounded-lg transition-all cursor-pointer ${
                isActive
                  ? 'bg-white text-slate-800 shadow-sm'
                  : 'text-slate-500 hover:text-slate-700'
              }`}
            >
              <Icon size={15} />
              {tab.label}
            </button>
          )
        })}
      </div>

      <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-5">
        {active === 'sql' && (
          <SqlBlock
            sql={displaySql}
            attempts={attempts}
            valid={valid}
            onSqlChange={handleSqlChange}
            onRunSql={handleRunSql}
          />
        )}
        {active === 'data' && <DataTable data={data} />}
        {active === 'chart' && <ChartView data={data} analysis={analysis} />}
        {active === 'analysis' && <AnalysisCard analysis={analysis} />}
        {active === 'strategy' && <RecommendationCard strategy={strategy} />}
      </div>

      <RatingWidget queryId={queryId} />
    </div>
  )
}
