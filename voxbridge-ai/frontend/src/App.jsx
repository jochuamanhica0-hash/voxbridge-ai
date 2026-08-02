import { useState, useCallback } from 'react'
import { useWebSocket } from './hooks/useWebSocket'
import VoicePanel from './components/VoicePanel'
import FeedbackPanel from './components/FeedbackPanel'
import TherapySession from './components/TherapySession'
import ErrorPatternView from './components/ErrorPatternView'
import ProgressView from './components/ProgressView'
import './App.css'

const TABS = [
  { id: 'voice', label: 'Voice Control' },
  { id: 'therapy', label: 'Therapy' },
  { id: 'errors', label: 'Error Patterns' },
  { id: 'progress', label: 'Progress' },
]

export default function App() {
  const [tab, setTab] = useState('voice')
  const [latestFeedback, setLatestFeedback] = useState(null)
  const [latestResult, setLatestResult] = useState(null)

  // Handle messages pushed from backend via WebSocket
  const handleMessage = useCallback((msg) => {
    if (msg.type === 'therapy_feedback') {
      // WS sends top-level fields; normalise into the shape FeedbackPanel expects
      // (REST path uses 'identified_errors' and 'exercises'; WS uses 'errors')
      setLatestFeedback({
        guidance:          msg.guidance          || [],
        identified_errors: msg.errors            || [],
        exercises:         msg.exercises         || [],
        tone_errors:       msg.tone_errors       || [],
      })
    }
    // Server emits 'transcription', not 'transcription_result'
    if (msg.type === 'transcription') {
      setLatestResult(msg)
    }
  }, [])

  const { send, status: wsStatus } = useWebSocket({ onMessage: handleMessage })

  // Called by VoicePanel when a result comes back
  const handleVoiceResult = useCallback((entry) => {
    if (entry.therapy) {
      setLatestFeedback(entry.therapy)
    }
  }, [])

  return (
    <div className="app-shell">
      {/* Tab bar */}
      <nav className="tab-bar">
        {TABS.map(t => (
          <button
            key={t.id}
            className={`tab-btn ${tab === t.id ? 'active' : ''}`}
            onClick={() => setTab(t.id)}
          >
            {t.label}
          </button>
        ))}
      </nav>

      {/* Content */}
      <main className="app-content">
        {tab === 'voice' && (
          <div className="two-col">
            <VoicePanel
              onResult={handleVoiceResult}
              wsStatus={wsStatus}
              send={send}
            />
            <FeedbackPanel feedback={latestFeedback} />
          </div>
        )}
        {tab === 'therapy' && (
          <TherapySession />
        )}
        {tab === 'errors' && (
          <div className="single-col">
            <ErrorPatternView />
          </div>
        )}
        {tab === 'progress' && (
          <div className="single-col">
            <ProgressView />
          </div>
        )}
      </main>
    </div>
  )
}
