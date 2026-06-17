import { useRef, useCallback, useState } from 'react'

// FIX 1: Use window.location.host to route correctly through Vite's proxy instead of hardcoding :8000
const WS_URL = `ws://${window.location.host}/ws`

export default function useWebSocket() {
  const ws = useRef(null)
  const queue = useRef([])
  const [connectionState, setConnectionState] = useState('disconnected')

  const connect = useCallback((onMessage) => {
    if (ws.current?.readyState === WebSocket.OPEN) return
    if (ws.current?.readyState === WebSocket.CONNECTING) return

    console.log("🔌 Connecting to WebSocket at", WS_URL)
    setConnectionState('connecting')
    const socket = new WebSocket(WS_URL)
    ws.current = socket

    socket.onopen = () => {
      console.log(`✅ WebSocket Opened! Sending queue: ${queue.current.length} items`)
      setConnectionState('connected')
      for (const msg of queue.current) {
        socket.send(JSON.stringify(msg))
      }
      queue.current = []
    }

    socket.onclose = () => {
      console.log("❌ WebSocket Closed")
      setConnectionState('disconnected')
      if (ws.current === socket) ws.current = null
    }

    socket.onerror = (err) => {
      console.error("💥 WebSocket Error:", err)
      setConnectionState('disconnected')
      if (ws.current === socket) ws.current = null
    }

    socket.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        onMessage(data)
      } catch {}
    }
  }, [])

  const send = useCallback((data) => {
    console.log("📤 Attempting to send:", data, "| readyState:", ws.current?.readyState)
    if (ws.current?.readyState === WebSocket.OPEN) {
      ws.current.send(JSON.stringify(data))
      console.log("📤 Sent immediately")
      return true
    }
    console.log("⏳ Socket not ready, queueing message")
    queue.current.push(data)
    return false
  }, [])

  const disconnect = useCallback(() => {
    console.log("🛑 Disconnect called by React cleanup!")
    ws.current?.close()
    ws.current = null
    queue.current = []
    setConnectionState('disconnected')
  }, [])

  return { connectionState, connect, send, disconnect }
}
