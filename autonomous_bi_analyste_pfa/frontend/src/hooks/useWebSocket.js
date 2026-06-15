import { useRef, useCallback, useState } from 'react'

const WS_URL = `ws://${window.location.hostname}:8000/ws`

export default function useWebSocket() {
  const ws = useRef(null)
  const queue = useRef([])
  const [connectionState, setConnectionState] = useState('disconnected')

  const connect = useCallback((onMessage) => {
    if (ws.current?.readyState === WebSocket.OPEN) return
    if (ws.current?.readyState === WebSocket.CONNECTING) return

    setConnectionState('connecting')
    const socket = new WebSocket(WS_URL)
    ws.current = socket

    socket.onopen = () => {
      setConnectionState('connected')
      for (const msg of queue.current) {
        socket.send(JSON.stringify(msg))
      }
      queue.current = []
    }

    socket.onclose = () => {
      setConnectionState('disconnected')
      ws.current = null
    }

    socket.onerror = () => {
      setConnectionState('disconnected')
      ws.current = null
    }

    socket.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        onMessage(data)
      } catch {}
    }
  }, [])

  const send = useCallback((data) => {
    if (ws.current?.readyState === WebSocket.OPEN) {
      ws.current.send(JSON.stringify(data))
      return true
    }
    queue.current.push(data)
    return false
  }, [])

  const disconnect = useCallback(() => {
    ws.current?.close()
    ws.current = null
    queue.current = []
    setConnectionState('disconnected')
  }, [])

  return { connectionState, connect, send, disconnect }
}
