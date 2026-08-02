import { useEffect, useRef, useCallback, useState } from 'react'

const WS_URL = 'ws://127.0.0.1:8765/ws'
const BASE_RECONNECT_DELAY = 1000  // ms — first retry
const MAX_RECONNECT_DELAY  = 30000 // ms — cap at 30 s
const MAX_RECONNECT = 15

/** Exponential backoff with ±15% jitter to avoid thundering-herd on server restart. */
function reconnectDelay(attempt) {
  const base = Math.min(BASE_RECONNECT_DELAY * 2 ** attempt, MAX_RECONNECT_DELAY)
  return base * (0.85 + Math.random() * 0.30)
}

export function useWebSocket({ onMessage }) {
  const wsRef = useRef(null)
  const reconnectCount = useRef(0)
  const reconnectTimer = useRef(null)
  const onMessageRef = useRef(onMessage)
  onMessageRef.current = onMessage

  const [status, setStatus] = useState('connecting') // connecting | open | closed | error

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) return

    try {
      const ws = new WebSocket(WS_URL)
      wsRef.current = ws

      ws.onopen = () => {
        setStatus('open')
        reconnectCount.current = 0
        console.log('WebSocket connected')
      }

      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data)
          onMessageRef.current?.(data)
        } catch (e) {
          console.error('WS message parse error:', e)
        }
      }

      ws.onerror = (e) => {
        console.error('WebSocket error:', e)
        setStatus('error')
      }

      ws.onclose = () => {
        setStatus('closed')
        wsRef.current = null
        if (reconnectCount.current < MAX_RECONNECT) {
          const delay = reconnectDelay(reconnectCount.current)
          console.log(`WS reconnect attempt ${reconnectCount.current + 1} in ${Math.round(delay)}ms`)
          reconnectCount.current++
          reconnectTimer.current = setTimeout(connect, delay)
        } else {
          console.warn('WS max reconnect attempts reached — giving up')
        }
      }
    } catch (e) {
      console.error('Failed to create WebSocket:', e)
      setStatus('error')
    }
  }, [])

  useEffect(() => {
    connect()
    return () => {
      clearTimeout(reconnectTimer.current)
      wsRef.current?.close()
    }
  }, [connect])

  const send = useCallback((data) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(data))
      return true
    }
    return false
  }, [])

  return { send, status }
}
