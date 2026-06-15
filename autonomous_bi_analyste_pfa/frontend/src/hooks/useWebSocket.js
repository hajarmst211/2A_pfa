import { useRef, useCallback, useState } from 'react'

const WS_URL = `ws://${window.location.hostname}:8000/ws`

export default function useWebSocket() {
  const ws = useRef(null)
  const [connected, setConnected] = useState(false)

  const connect = useCallback((onMessage) => {
    if (ws.current?.readyState === WebSocket.OPEN) return
    const socket = new WebSocket(WS_URL)
    ws.current = socket

    socket.onopen = () => setConnected(true)
    socket.onclose = () => setConnected(false)
    socket.onerror = () => setConnected(false)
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
    }
  }, [])

  const disconnect = useCallback(() => {
    ws.current?.close()
    ws.current = null
    setConnected(false)
  }, [])

  return { connected, connect, send, disconnect }
}
