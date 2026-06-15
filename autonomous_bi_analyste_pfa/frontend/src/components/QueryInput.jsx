import { useState } from 'react'
import { Send, Sparkles, Loader2 } from 'lucide-react'

export default function QueryInput({ onAsk, disabled }) {
  const [value, setValue] = useState('')

  const handleSubmit = () => {
    const q = value.trim()
    if (!q || disabled) return
    onAsk(q)
  }

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-1 flex items-center gap-1">
      <div className="flex-1 flex items-center gap-2 px-3">
        <Sparkles size={16} className="text-blue-400 shrink-0" />
        <input
          type="text"
          value={value}
          onChange={(e) => setValue(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && handleSubmit()}
          placeholder="Ask a business question..."
          disabled={disabled}
          className="w-full py-2.5 text-sm text-slate-800 placeholder:text-slate-400 bg-transparent border-none outline-none disabled:opacity-50"
        />
      </div>
      <button
        onClick={handleSubmit}
        disabled={disabled || !value.trim()}
        className="flex items-center gap-2 px-4 py-2.5 bg-blue-600 hover:bg-blue-700 disabled:bg-blue-300 text-white text-sm font-medium rounded-lg transition-colors cursor-pointer disabled:cursor-not-allowed"
      >
        {disabled ? <Loader2 size={15} className="animate-spin" /> : <Send size={15} />}
        {disabled ? 'Processing...' : 'Analyze'}
      </button>
    </div>
  )
}
