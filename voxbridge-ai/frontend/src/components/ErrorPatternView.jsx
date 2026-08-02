import { useState, useEffect } from 'react'
import './ErrorPatternView.css'

const API_URL = 'http://127.0.0.1:8765'

export default function ErrorPatternView() {
  const [errors, setErrors] = useState([])
  const [loading, setLoading] = useState(true)

  const load = async () => {
    setLoading(true)
    try {
      const resp = await fetch(`${API_URL}/api/errors/top?limit=10`)
      if (resp.ok) {
        const data = await resp.json()
        setErrors(data.errors || [])
      }
    } catch (e) {
      console.error('Failed to load errors:', e)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
    const iv = setInterval(load, 15000)
    return () => clearInterval(iv)
  }, [])

  if (loading) {
    return (
      <div className="error-pattern-view card epv-empty">
        <p>Loading patterns...</p>
      </div>
    )
  }

  if (errors.length === 0) {
    return (
      <div className="error-pattern-view card epv-empty">
        <p className="epv-empty-title">Error Patterns</p>
        <p className="epv-empty-hint">
          Speak a few phrases and recurring error patterns will appear here.
        </p>
      </div>
    )
  }

  // Max count for bar scaling
  const maxCount = Math.max(...errors.map(e => e.count), 1)

  return (
    <div className="error-pattern-view card">
      <div className="epv-header">
        <p className="epv-title">Error Patterns</p>
        <button className="epv-refresh" onClick={load} title="Refresh">
          <RefreshIcon />
        </button>
      </div>

      <ul className="epv-list">
        {errors.map((e, i) => (
          <li key={i} className="epv-item">
            <div className="epv-info">
              <span className="epv-pattern">
                {e.error_type === 'substitution' && `${e.expected} → ${e.produced}`}
                {e.error_type === 'omission' && `omit: ${e.expected}`}
                {e.error_type === 'tone_error' && `Tone ${e.expected} → ${e.produced}`}
                {e.error_type === 'low_clarity' && `unclear: ${e.expected}`}
                {!['substitution','omission','tone_error','low_clarity'].includes(e.error_type) && e.expected}
              </span>
              <span className="epv-type badge badge-gray">{e.error_type?.replace(/_/g, ' ')}</span>
              <span className="epv-count">{e.count}x</span>
            </div>
            <div className="epv-bar-track">
              <div
                className="epv-bar"
                style={{ width: `${(e.count / maxCount) * 100}%` }}
              />
            </div>
            {e.context_word && (
              <p className="epv-context">seen in: <em>{e.context_word}</em></p>
            )}
          </li>
        ))}
      </ul>
    </div>
  )
}

function RefreshIcon() {
  return (
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none"
      stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M23 4v6h-6" />
      <path d="M1 20v-6h6" />
      <path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15" />
    </svg>
  )
}
