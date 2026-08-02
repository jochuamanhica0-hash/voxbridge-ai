import { useState, useEffect, useRef, useCallback } from 'react'
import { useAudioRecorder } from '../hooks/useAudioRecorder'
import './VoicePanel.css'

const API_URL = 'http://127.0.0.1:8765'

export default function VoicePanel({ onResult, wsStatus }) {
  const [recState, setRecState] = useState('idle') // idle | recording | processing
  const [lastText, setLastText] = useState('')
  const [lastCommand, setLastCommand] = useState(null)
  const [history, setHistory] = useState([])
  const recorder = useRef(useAudioRecorder())

  // Push-to-talk: spacebar hold
  useEffect(() => {
    const onKeyDown = (e) => {
      if (e.code === 'Space' && e.target.tagName !== 'INPUT' && recState === 'idle') {
        e.preventDefault()
        startRecording()
      }
    }
    const onKeyUp = (e) => {
      if (e.code === 'Space' && e.target.tagName !== 'INPUT' && recState === 'recording') {
        e.preventDefault()
        stopAndProcess()
      }
    }
    window.addEventListener('keydown', onKeyDown)
    window.addEventListener('keyup', onKeyUp)
    return () => {
      window.removeEventListener('keydown', onKeyDown)
      window.removeEventListener('keyup', onKeyUp)
    }
  }, [recState])

  const startRecording = useCallback(async () => {
    if (recState !== 'idle') return
    try {
      await recorder.current.start()
      setRecState('recording')
    } catch (err) {
      console.error('Mic error:', err)
    }
  }, [recState])

  const stopAndProcess = useCallback(async () => {
    if (recState !== 'recording') return
    setRecState('processing')

    try {
      const wavBlob = recorder.current.stop()
      const formData = new FormData()
      formData.append('audio', wavBlob, 'recording.wav')

      const resp = await fetch(`${API_URL}/api/transcribe?mode=command`, {
        method: 'POST',
        body: formData,
      })

      if (resp.ok) {
        const data = await resp.json()
        processResult(data)
      } else {
        console.error('Transcription failed:', resp.status)
        setRecState('idle')
      }
    } catch (err) {
      console.error('Upload error:', err)
      setRecState('idle')
    }
  }, [recState])

  const processResult = (data) => {
    const text = data.text || ''
    const cmd = data.command_result || null
    const therapy = data.therapy || null

    setLastText(text)
    setLastCommand(cmd)

    const entry = { id: Date.now(), text, cmd, therapy, ts: new Date().toLocaleTimeString() }
    setHistory(prev => [entry, ...prev].slice(0, 20))
    onResult?.(entry)
    setRecState('idle')
  }

  const buttonLabel =
    recState === 'recording' ? 'Listening...' :
    recState === 'processing' ? 'Processing...' : 'Hold to Speak'

  const connDot =
    wsStatus === 'open' ? 'dot-green' :
    wsStatus === 'connecting' ? 'dot-yellow' : 'dot-red'

  return (
    <div className="voice-panel card">
      <div className="vp-status-bar">
        <span className="vp-title">VoxBridge AI</span>
        <span className={`conn-dot ${connDot}`} title={`Backend: ${wsStatus}`} />
      </div>

      <div className="vp-center">
        <button
          className={`mic-btn ${recState}`}
          onMouseDown={startRecording}
          onMouseUp={stopAndProcess}
          onTouchStart={startRecording}
          onTouchEnd={stopAndProcess}
          disabled={recState === 'processing'}
        >
          <MicIcon active={recState === 'recording'} />
        </button>
        <p className="mic-label">{buttonLabel}</p>
        <p className="mic-hint">or hold Spacebar</p>
      </div>

      {lastText && (
        <div className="vp-last-text">
          <span className="badge badge-gray">Heard</span>
          <p className="last-text-body">{lastText}</p>
          {lastCommand && (
            <div className="cmd-confirm">
              <span className="badge badge-blue">{lastCommand.controller}.{lastCommand.action}</span>
              {lastCommand.result && <span className="cmd-result">{lastCommand.result}</span>}
            </div>
          )}
          {!lastCommand && lastText && <span className="badge badge-gray">Dictated</span>}
        </div>
      )}

      {history.length > 0 && (
        <div className="vp-history">
          <p className="history-label">Recent</p>
          <ul className="history-list">
            {history.slice(0, 5).map(h => (
              <li key={h.id} className="history-item">
                <span className="history-time">{h.ts}</span>
                <span className="history-text">{h.text || '—'}</span>
                {h.cmd && <span className="badge badge-blue" style={{ fontSize: 10 }}>{h.cmd.action}</span>}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}

function MicIcon({ active }) {
  return (
    <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor"
      strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <rect x="9" y="2" width="6" height="13" rx="3" fill={active ? 'currentColor' : 'none'} />
      <path d="M5 10a7 7 0 0 0 14 0" />
      <line x1="12" y1="19" x2="12" y2="22" />
      <line x1="8" y1="22" x2="16" y2="22" />
    </svg>
  )
}
