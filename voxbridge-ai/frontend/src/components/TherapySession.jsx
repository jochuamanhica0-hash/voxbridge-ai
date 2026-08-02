import { useState, useEffect } from 'react'
import './TherapySession.css'

const API_URL = 'http://127.0.0.1:8765'

export default function TherapySession() {
  const [exercises, setExercises] = useState([])
  const [idx, setIdx] = useState(0)
  const [language, setLanguage] = useState('zh')
  const [level, setLevel] = useState(1)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadExercises()
  }, [language, level])

  const loadExercises = async () => {
    setLoading(true)
    try {
      const params = new URLSearchParams({ language, level })
      const resp = await fetch(`${API_URL}/api/exercises?${params}`)
      if (resp.ok) {
        const data = await resp.json()
        setExercises(data.exercises || [])
        setIdx(0)
      }
    } catch (e) {
      console.error('Failed to load exercises:', e)
    } finally {
      setLoading(false)
    }
  }

  const current = exercises[idx]

  const next = () => setIdx(i => Math.min(i + 1, exercises.length - 1))
  const prev = () => setIdx(i => Math.max(i - 1, 0))

  if (loading) {
    return (
      <div className="therapy-session card ts-loading">
        <p>Loading exercises...</p>
      </div>
    )
  }

  if (!current) {
    return (
      <div className="therapy-session card ts-empty">
        <p>No exercises found.</p>
      </div>
    )
  }

  return (
    <div className="therapy-session card">
      {/* Controls */}
      <div className="ts-header">
        <p className="ts-title">Therapy Session</p>
        <div className="ts-controls">
          <select value={language} onChange={e => setLanguage(e.target.value)} className="ts-select">
            <option value="zh">Mandarin</option>
            <option value="en">English</option>
          </select>
          <select value={level} onChange={e => setLevel(Number(e.target.value))} className="ts-select">
            <option value={1}>Beginner</option>
            <option value={2}>Intermediate</option>
          </select>
        </div>
      </div>

      {/* Progress indicator */}
      <div className="ts-progress">
        <span className="ts-progress-text">{idx + 1} / {exercises.length}</span>
        <div className="ts-progress-bar">
          <div
            className="ts-progress-fill"
            style={{ width: `${((idx + 1) / exercises.length) * 100}%` }}
          />
        </div>
      </div>

      {/* Exercise card */}
      <div className="ts-card">
        {current.type && (
          <span className="badge badge-blue">{current.type.replace(/_/g, ' ')}</span>
        )}

        <p className="ts-target-label">Say this phrase</p>
        <p className="ts-target">{current.display_text || current.target}</p>

        {current.pinyin && (
          <p className="ts-romanization">{current.pinyin}</p>
        )}

        {current.meaning && (
          <p className="ts-translation">{current.meaning}</p>
        )}

        {current.focus && (
          <div className="ts-focus">
            <p className="ts-focus-label">Clinical focus</p>
            <p className="ts-focus-text">{current.focus}</p>
          </div>
        )}

        {current.slp_guidance && (
          <div className="ts-instruction">
            <p className="ts-instruction-text">{current.slp_guidance}</p>
          </div>
        )}

        {current.is_also_command && (
          <div className="ts-command-note">
            <span className="badge badge-green">Also a command</span>
            <span className="ts-command-text">Saying this phrase also controls your computer</span>
          </div>
        )}
      </div>

      {/* Navigation */}
      <div className="ts-nav">
        <button className="ts-btn" onClick={prev} disabled={idx === 0}>
          Previous
        </button>
        <button className="ts-btn ts-btn-primary" onClick={next} disabled={idx === exercises.length - 1}>
          Next
        </button>
      </div>
    </div>
  )
}
