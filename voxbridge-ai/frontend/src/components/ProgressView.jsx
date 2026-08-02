import { useState, useEffect } from 'react'
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend
} from 'recharts'
import './ProgressView.css'

const API_URL = 'http://127.0.0.1:8765'

export default function ProgressView() {
  const [summary, setSummary] = useState(null)
  const [loading, setLoading] = useState(true)

  const load = async () => {
    setLoading(true)
    try {
      const resp = await fetch(`${API_URL}/api/progress/summary`)
      if (resp.ok) {
        const data = await resp.json()
        setSummary(data)
      }
    } catch (e) {
      console.error('Failed to load progress:', e)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [])

  if (loading) {
    return (
      <div className="progress-view card pv-empty">
        <p>Loading progress...</p>
      </div>
    )
  }

  if (!summary) {
    return (
      <div className="progress-view card pv-empty">
        <p>No progress data yet.</p>
      </div>
    )
  }

  const { total_utterances, total_errors, unique_error_patterns, session_count } = summary

  // Build mock time-series from summary (real data would need per-session breakdown)
  // This displays cumulative data in the current session
  const chartData = [
    { name: 'Session start', errors: 0 },
    { name: 'Now', errors: total_errors || 0 },
  ]

  return (
    <div className="progress-view card">
      <div className="pv-header">
        <p className="pv-title">Progress</p>
        <button className="pv-refresh" onClick={load} title="Refresh">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none"
            stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M23 4v6h-6" />
            <path d="M1 20v-6h6" />
            <path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15" />
          </svg>
        </button>
      </div>

      {/* Stats grid */}
      <div className="pv-stats">
        <div className="pv-stat">
          <span className="pv-stat-num">{total_utterances || 0}</span>
          <span className="pv-stat-label">Utterances</span>
        </div>
        <div className="pv-stat">
          <span className="pv-stat-num">{total_errors || 0}</span>
          <span className="pv-stat-label">Total Errors</span>
        </div>
        <div className="pv-stat">
          <span className="pv-stat-num">{unique_error_patterns || 0}</span>
          <span className="pv-stat-label">Error Types</span>
        </div>
        <div className="pv-stat">
          <span className="pv-stat-num">{session_count || 1}</span>
          <span className="pv-stat-label">Sessions</span>
        </div>
      </div>

      {/* Chart */}
      <div className="pv-chart-wrap">
        <p className="pv-chart-label">Error frequency over time</p>
        <ResponsiveContainer width="100%" height={140}>
          <LineChart data={chartData} margin={{ top: 4, right: 8, left: -20, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#2a2e45" />
            <XAxis
              dataKey="name"
              tick={{ fill: '#555a75', fontSize: 11 }}
              axisLine={{ stroke: '#2a2e45' }}
              tickLine={false}
            />
            <YAxis
              tick={{ fill: '#555a75', fontSize: 11 }}
              axisLine={false}
              tickLine={false}
            />
            <Tooltip
              contentStyle={{
                background: '#1e2232',
                border: '1px solid #2a2e45',
                borderRadius: 8,
                color: '#e8eaf0',
                fontSize: 12,
              }}
            />
            <Line
              type="monotone"
              dataKey="errors"
              stroke="#4f7cff"
              strokeWidth={2}
              dot={{ fill: '#4f7cff', r: 3 }}
              activeDot={{ r: 5 }}
              name="Errors"
            />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Top error patterns */}
      {summary.top_errors && summary.top_errors.length > 0 && (
        <div className="pv-top-errors">
          <p className="pv-sub-label">Top recurring errors</p>
          {summary.top_errors.slice(0, 4).map((e, i) => (
            <div key={i} className="pv-top-error-row">
              <span className="pv-rank">{i + 1}</span>
              <span className="pv-error-desc">
                {e.error_type === 'substitution' && `${e.expected} → ${e.produced}`}
                {e.error_type === 'tone_error' && `Tone ${e.expected} → ${e.produced}`}
                {e.error_type === 'omission' && `omit: ${e.expected}`}
                {e.error_type === 'low_clarity' && `unclear: ${e.expected}`}
                {!e.error_type && e.expected}
              </span>
              <span className="pv-error-count">{e.count}x</span>
            </div>
          ))}
        </div>
      )}

      <p className="pv-note">
        Error patterns are tracked per-user across sessions.
        Use the Error Patterns tab for detailed breakdown.
      </p>
    </div>
  )
}
