import { useState } from 'react'
import { Star } from 'lucide-react'

export default function RatingWidget({ queryId }) {
  const [rating, setRating] = useState(0)
  const [hover, setHover] = useState(0)
  const [feedback, setFeedback] = useState('')
  const [submitted, setSubmitted] = useState(false)
  const [sending, setSending] = useState(false)

  if (!queryId || submitted) {
    if (submitted) {
      return (
        <div className="mt-6 bg-emerald-50 border-2 border-emerald-300 border-dashed rounded-2xl p-6 text-center">
          <p className="text-sm font-medium text-emerald-700">&#x2714; Thank you for your feedback!</p>
        </div>
      )
    }
    return null
  }

  const handleSubmit = async () => {
    if (rating === 0) return
    setSending(true)
    try {
      await fetch('/api/ratings', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query_id: queryId, rating, feedback }),
      })
      setSubmitted(true)
    } catch {
      // silent
    }
    setSending(false)
  }

  return (
    <div className="mt-6 bg-gradient-to-br from-blue-50 to-sky-50 border-2 border-dashed border-blue-200 rounded-2xl p-6 text-center">
      <h3 className="text-sm font-semibold text-slate-700 mb-1">How would you rate this response?</h3>
      <p className="text-xs text-slate-500 mb-3">Your feedback helps improve the system.</p>

      <div className="flex justify-center gap-1 mb-4">
        {[1, 2, 3, 4, 5].map((star) => (
          <button
            key={star}
            onClick={() => setRating(star)}
            onMouseEnter={() => setHover(star)}
            onMouseLeave={() => setHover(0)}
            className="cursor-pointer transition-transform hover:scale-110 p-0.5"
          >
            <Star
              size={28}
              className={`transition-colors ${
                star <= (hover || rating)
                  ? 'fill-amber-400 text-amber-400'
                  : 'fill-none text-slate-300'
              }`}
            />
          </button>
        ))}
      </div>

      <input
        type="text"
        value={feedback}
        onChange={(e) => setFeedback(e.target.value)}
        placeholder="Optional feedback..."
        className="w-full max-w-md mx-auto px-3 py-2 text-sm border border-slate-200 rounded-lg bg-white placeholder:text-slate-400 outline-none focus:border-blue-400 focus:ring-2 focus:ring-blue-100 transition-all mb-3"
      />

      <button
        onClick={handleSubmit}
        disabled={rating === 0 || sending}
        className="px-6 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-blue-300 text-white text-sm font-medium rounded-lg transition-colors cursor-pointer disabled:cursor-not-allowed"
      >
        {sending ? 'Submitting...' : 'Submit Rating'}
      </button>
    </div>
  )
}
