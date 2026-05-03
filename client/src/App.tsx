import { useState, useEffect, useRef, KeyboardEvent } from 'react'
import './App.css'

interface LogEntry {
  text: string;
  type: 'status' | 'action' | 'error' | 'user';
}

function App() {
  const [status, setStatus] = useState('Listening...')
  const [logs, setLogs] = useState<LogEntry[]>([])
  const [inputValue, setInputValue] = useState('')
  const wsRef = useRef<WebSocket | null>(null)
  const logsEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    // Initialize WebSocket connection
    const ws = new WebSocket('ws://127.0.0.1:8000/ws')
    wsRef.current = ws

    ws.onopen = () => {
      setStatus('Listening...')
      setLogs(prev => [...prev, { text: '> System initialized. Connection established.', type: 'status' }])
    }

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        if (data.type === 'status' || data.type === 'action') {
          if (data.is_stream) {
            setLogs(prev => {
              const newLogs = [...prev]
              const lastIndex = newLogs.length - 1
              const lastLog = newLogs[lastIndex]
              
              if (lastLog && lastLog.type === 'action') {
                // Must clone the object to avoid mutating state directly in strict mode
                newLogs[lastIndex] = { ...lastLog, text: lastLog.text + data.message }
              } else {
                newLogs.push({ text: `> [OLLAMA] ${data.message}`, type: 'action' })
              }
              return newLogs
            })
          } else {
            setLogs(prev => [...prev, { text: `> [${data.status.toUpperCase()}] ${data.message}`, type: 'status' }])
            if (data.status === 'thinking') {
              setStatus('Thinking...')
            } else if (data.status === 'acting') {
              setStatus('Executing...')
            } else if (data.status === 'idle') {
              setStatus('Listening...')
            }
          }
        }
      } catch (e) {
        console.error("Failed to parse WS message", e)
      }
    }

    ws.onclose = () => {
      setStatus('Disconnected')
      setLogs(prev => [...prev, { text: '> Connection to core lost. Retrying...', type: 'error' }])
    }

    return () => {
      ws.close()
    }
  }, [])

  useEffect(() => {
    // Scroll to bottom of logs
    logsEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [logs])

  const handleKeyDown = (e: KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter' && inputValue.trim()) {
      const command = inputValue.trim()
      setLogs(prev => [...prev, { text: `> You: ${command}`, type: 'user' }])
      setInputValue('')
      
      if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify({ type: 'command', text: command }))
      } else {
        setLogs(prev => [...prev, { text: '> Error: Cannot send command. Core disconnected.', type: 'error' }])
      }
    }
  }

  // Determine orb color based on status
  let orbClass = 'pulse-blue'
  if (status === 'Thinking...') orbClass = 'pulse-cyan'
  if (status === 'Executing...') orbClass = 'pulse-amber'
  if (status === 'Disconnected') orbClass = 'pulse-red'

  return (
    <div className="or1y-container">
      <div className="top-bar">
        <div className="drag-handle"></div>
        <div className={`status-orb ${orbClass}`}></div>
        <h1 className="title">or1y</h1>
      </div>
      
      <div className="activity-log">
        {logs.map((log, i) => (
          <div key={i} className={`log-entry ${log.type}`}>
            {log.text}
          </div>
        ))}
        <div ref={logsEndRef} />
      </div>

      <div className="input-area">
        <input 
          type="text" 
          placeholder="Command or1y..." 
          className="command-input" 
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          onKeyDown={handleKeyDown}
        />
      </div>
    </div>
  )
}

export default App
