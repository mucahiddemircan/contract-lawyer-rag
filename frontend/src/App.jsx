import { useState, useRef, useEffect } from 'react'
import './App.css'
import ReactMarkdown from 'react-markdown'
import Typewriter from './components/Typewriter'
import { Bot, X, Copy, Plus, SendHorizontal } from 'lucide-react'

function App() {
  const [messages, setMessages] = useState([
    { role: 'model', content: 'Merhaba! Ben Demircan Tech yapay zeka asistanıyım. Sözleşme ile ilgili size nasıl yardımcı olabilirim?' }
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [chatHistory, setChatHistory] = useState([])
  const [isOpen, setIsOpen] = useState(false)
  const chatBoxRef = useRef(null)

  const scrollToBottom = () => {
    if (chatBoxRef.current) {
      chatBoxRef.current.scrollTop = chatBoxRef.current.scrollHeight
    }
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages, loading])

  const resetChat = () => {
    setMessages([
      { role: 'model', content: 'Merhaba! Ben Demircan Tech yapay zeka asistanıyım. Sözleşme ile ilgili size nasıl yardımcı olabilirim?' }
    ])
    setChatHistory([])
    setInput('')
  }

  const askQuestion = async () => {
    const question = input.trim()
    if (!question || loading) return

    const newUserMessage = { role: 'user', content: question }
    setMessages(prev => [...prev, newUserMessage])
    setInput('')
    setLoading(true)

    try {
      const response = await fetch('http://localhost:8000/ask', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          question: question,
          history: chatHistory
        }),
      })

      const data = await response.json()

      const newHistory = [
        ...chatHistory,
        { role: 'user', content: question },
        { role: 'model', content: data.answer }
      ]

      const slicedHistory = newHistory.length > 20 ? newHistory.slice(-20) : newHistory
      setChatHistory(slicedHistory)
      setMessages(prev => [...prev, { role: 'model', content: data.answer }])
    } catch (error) {
      setMessages(prev => [...prev, { role: 'model', content: 'Hata: Sunucuya bağlanılamadı.' }])
    } finally {
      setLoading(false)
    }
  }

  const handleEnter = (e) => {
    if (e.key === 'Enter') askQuestion()
  }

  return (
    <div className="app-container">
      {/* Launcher Button */}
      <button
        className={`chat-launcher ${isOpen ? 'launcher-active' : ''}`}
        onClick={() => setIsOpen(!isOpen)}
        title={isOpen ? "Kapat" : "Sohbet Başlat"}
      >
        <span className="launcher-icon">
          {isOpen ? <X size={24} /> : <Bot size={24} />}
        </span>
      </button>

      {/* Chat Window */}
      <div className={`chat-container ${isOpen ? 'chat-open' : 'chat-closed'}`}>
        <div className="header">
          <div className="header-title">
            <Bot size={20} color="#8ab4f8" />
            <h1>Sözleşme Asistanı</h1>
          </div>
          <div className="header-actions">
            <button className="icon-btn" onClick={resetChat} title="Yeni Sohbet">
              <Plus size={20} />
            </button>
            <button className="icon-btn" onClick={() => setIsOpen(false)} title="Kapat">
              <X size={20} />
            </button>
          </div>
        </div>

        <div className="messages" ref={chatBoxRef}>
          {messages.map((msg, index) => (
            <div key={index} className={`message-wrapper ${msg.role === 'user' ? 'user-msg-container' : 'ai-msg-container'}`}>
              {msg.role === 'model' && <Bot size={20} color="#8ab4f8" style={{ marginTop: '4px' }} />}
              <div className={msg.role === 'user' ? 'user-msg' : 'ai-content'}>
                {msg.role === 'model' && index === messages.length - 1 ? (
                  <Typewriter
                    text={msg.content}
                    speed={3}
                    onComplete={() => scrollToBottom()}
                  />
                ) : (

                  <ReactMarkdown>{msg.content}</ReactMarkdown>
                )}

                {msg.role === 'model' && (
                  <div className="ai-actions">
                    <button className="ai-action-btn" title="Kopyala">
                      <Copy size={14} />
                    </button>
                  </div>
                )}
              </div>
            </div>
          ))}

          {loading && (
            <div className="ai-msg-container">
              <Bot size={20} color="#8ab4f8" style={{ marginTop: '4px' }} />
              <div className="loading-dots">
                <div className="dot"></div>
                <div className="dot"></div>
                <div className="dot"></div>
              </div>
            </div>
          )}
        </div>

        <div className="input-container">
          <div className="input-wrapper">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleEnter}
              placeholder="Sözleşme hakkında bir soru sorun..."
            />
            <button
              className="send-btn"
              onClick={askQuestion}
              disabled={loading || !input.trim()}
            >
              <SendHorizontal size={20} />
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}


export default App

