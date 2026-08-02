import './FeedbackPanel.css'

export default function FeedbackPanel({ feedback }) {
  if (!feedback) {
    return (
      <div className="feedback-panel card feedback-empty">
        <p className="fb-empty-title">Speech Feedback</p>
        <p className="fb-empty-hint">
          Speak a phrase and therapy feedback will appear here.<br />
          No scores — only targeted clinical guidance.
        </p>
      </div>
    )
  }

  // Backend sends 'exercises' (not 'suggested_exercises') in both REST and WS paths
  const { guidance = [], identified_errors = [], exercises = [], tone_errors = [] } = feedback

  // Merge tone_errors into the displayed chips so both paths render them
  const allErrors = [
    ...identified_errors,
    ...tone_errors.map(t => ({ type: 'tone_error', expected_tone: t.expected_tone, detected_tone: t.detected_tone, expected: t.expected_pinyin || String(t.expected_tone), produced: String(t.detected_tone) })),
  ]

  return (
    <div className="feedback-panel card">
      <p className="fb-section-label">Speech Feedback</p>

      {guidance.length === 0 ? (
        <div className="fb-clear">
          <span className="badge badge-green">Clear</span>
          <p className="fb-clear-text">Pronunciation clear. Try a longer phrase to identify patterns.</p>
        </div>
      ) : (
        <ul className="fb-guidance-list">
          {guidance.map((g, i) => (
            <li key={i} className="fb-guidance-item">
              <span className="fb-bullet" />
              <p className="fb-guidance-text">{g}</p>
            </li>
          ))}
        </ul>
      )}

      {allErrors.length > 0 && (
        <div className="fb-errors">
          <p className="fb-sub-label">Identified errors</p>
          <div className="fb-error-chips">
            {allErrors.map((e, i) => (
              <span key={i} className="fb-error-chip">
                {e.type === 'substitution' && `${e.expected} → ${e.produced}`}
                {e.type === 'omission' && `omit: ${e.expected}`}
                {e.type === 'tone_error' && `Tone ${e.expected_tone} → ${e.detected_tone}`}
                {e.type === 'low_clarity' && `unclear: ${e.word}`}
              </span>
            ))}
          </div>
        </div>
      )}

      {exercises.length > 0 && (
        <div className="fb-exercises">
          <p className="fb-sub-label">Practice</p>
          <div className="fb-exercise-pairs">
            {exercises.slice(0, 4).map((ex, i) => {
              const pairs = ex.target_pairs || ex
              return (
                <span key={i} className="fb-pair">
                  {Array.isArray(pairs) ? pairs.join(' / ') : String(pairs)}
                </span>
              )
            })}
          </div>
        </div>
      )}
    </div>
  )
}
