import { useState } from 'react'
import { AlertCircle, CheckCircle2, Edit2, Copy, Check, Play, X } from 'lucide-react'
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter'
import { dracula } from 'react-syntax-highlighter/dist/cjs/styles/prism'
import CodeEditor from '@uiw/react-textarea-code-editor'

export default function SqlBlock({ sql, attempts, valid, onSqlChange, onRunSql }) {
  const [isEditing, setIsEditing] = useState(false)
  const [copied, setCopied] = useState(false)
  const [editedText, setEditedText] = useState(sql)
  const [showConfirm, setShowConfirm] = useState(false)
  const [isModified, setIsModified] = useState(false)

  const handleCopy = () => {
    navigator.clipboard.writeText(editedText)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  const handleEdit = () => {
    const next = !isEditing
    setIsEditing(next)
    if (next) {
      setEditedText(sql)
      setIsModified(false)
    }
  }

  const handleChange = (value) => {
    setEditedText(value)
    setIsModified(value !== sql)
    onSqlChange?.(value)
  }

  const handleRun = () => {
    setShowConfirm(true)
  }

  const confirmRun = () => {
    setShowConfirm(false)
    setIsEditing(false)
    setIsModified(false)
    onRunSql?.(editedText)
  }

  if (!sql) {
    return <p className="text-sm text-slate-500">No SQL query was generated.</p>
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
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
        <div className="flex items-center gap-1">
          <button
            onClick={handleCopy}
            className="flex items-center gap-1 px-2 py-1 text-xs text-slate-500 hover:text-slate-700 hover:bg-slate-100 rounded transition-colors"
            title="Copy SQL"
          >
            {copied ? <Check size={14} className="text-emerald-500" /> : <Copy size={14} />}
            <span className="hidden sm:inline">{copied ? 'Copied!' : 'Copy'}</span>
          </button>
          <button
            onClick={handleEdit}
            className="flex items-center gap-1 px-2 py-1 text-xs text-slate-500 hover:text-slate-700 hover:bg-slate-100 rounded transition-colors"
            title={isEditing ? 'View' : 'Edit'}
          >
            <Edit2 size={14} />
            <span className="hidden sm:inline">{isEditing ? 'View' : 'Edit'}</span>
          </button>
        </div>
      </div>

      {isEditing ? (
        <div>
          <CodeEditor
            value={editedText}
            onChange={(e) => handleChange(e.target.value)}
            language="sql"
            height="200px"
            padding="12px"
            fontSize="13px"
            lineHeight="1.5"
            theme="dracula"
            style={{
              borderRadius: '8px',
              border: '1px solid #e2e8f0',
              backgroundColor: '#1e1e2e',
              color: '#f8f8f2',
              fontFamily: 'ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace',
            }}
            highlightStyle={{
              '.token.comment': { color: '#6272a4', fontStyle: 'italic' },
              '.token.keyword': { color: '#ff79c6' },
              '.token.operator': { color: '#ff79c6' },
              '.token.string': { color: '#f1fa8c' },
              '.token.function': { color: '#50fa7b' },
              '.token.number': { color: '#bd93f9' },
              '.token.punctuation': { color: '#f8f8f2' },
            }}
            placeholder="Enter SQL query..."
          />
          {isModified && (
            <div className="mt-2 flex justify-end">
              <button
                onClick={handleRun}
                className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-white bg-blue-600 hover:bg-blue-700 rounded-lg transition-colors"
              >
                <Play size={13} />
                Run Query & Update
              </button>
            </div>
          )}
        </div>
      ) : (
        <SyntaxHighlighter
          language="sql"
          style={dracula}
          customStyle={{
            borderRadius: '8px',
            border: '1px solid #e2e8f0',
            backgroundColor: '#1e1e2e',
            fontSize: '13px',
            lineHeight: '1.5',
          }}
        >
          {editedText}
        </SyntaxHighlighter>
      )}

      {showConfirm && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40">
          <div className="bg-white rounded-xl shadow-xl max-w-sm w-full p-5">
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-sm font-semibold text-slate-800">Run Edited SQL?</h3>
              <button onClick={() => setShowConfirm(false)} className="text-slate-400 hover:text-slate-600 cursor-pointer">
                <X size={16} />
              </button>
            </div>
            <p className="text-xs text-slate-600 mb-4">
              This will execute the modified SQL query and re-run analysis and strategy generation. The current results will be replaced.
            </p>
            <div className="flex gap-2 justify-end">
              <button
                onClick={() => setShowConfirm(false)}
                className="px-3 py-1.5 text-xs font-medium text-slate-600 hover:bg-slate-100 rounded-lg transition-colors cursor-pointer"
              >
                Cancel
              </button>
              <button
                onClick={confirmRun}
                className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-white bg-blue-600 hover:bg-blue-700 rounded-lg transition-colors cursor-pointer"
              >
                <Play size={13} />
                Run
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}