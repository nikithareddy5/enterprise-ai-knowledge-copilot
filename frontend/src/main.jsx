import React, { useState, useEffect, useRef } from 'react'
import { createRoot } from 'react-dom/client'
import {
  BrainCircuit, UploadCloud, FileText,
  Send, Bot, Plus, Database
} from 'lucide-react'
import './style.css'

function App() {
  const [messages, setMessages] = useState([])
  const [question, setQuestion] = useState('')
  const [documents, setDocuments] = useState([])
  const [busy, setBusy] = useState(false)
  const [uploading, setUploading] = useState(false)
  const [status, setStatus] = useState('')
  const [chunks, setChunks] = useState(0)
  const bottom = useRef(null)

  async function refreshStats() {
    try {
      const response = await fetch('/api/documents/stats')
      if (!response.ok) return
      const data = await response.json()
      setChunks(data.total_chunks || 0)
    } catch {}
  }

  useEffect(() => {
    refreshStats()
  }, [])

  useEffect(() => {
    bottom.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, busy])

  async function upload(file) {
    if (!file || uploading) return

    setUploading(true)
    setStatus('Indexing document...')

    const form = new FormData()
    form.append('file', file)

    try {
      const response = await fetch('/api/documents/upload', {
        method: 'POST',
        body: form
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Upload failed')
      }

      setDocuments(old => [...old, data])
      setStatus('Document indexed successfully.')
      refreshStats()
    } catch (error) {
      setStatus(error.message)
    } finally {
      setUploading(false)
    }
  }

  async function ask(event) {
    event.preventDefault()

    const text = question.trim()
    if (!text || busy) return

    setMessages(old => [...old, {
      role: 'user',
      content: text
    }])

    setQuestion('')
    setBusy(true)

    try {
      const response = await fetch('/api/chat/ask', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: text })
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Request failed')
      }

      setMessages(old => [...old, {
        role: 'assistant',
        content: data.answer,
        sources: data.sources || []
      }])
    } catch (error) {
      setMessages(old => [...old, {
        role: 'assistant',
        content: error.message,
        sources: []
      }])
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="layout">
      <aside>
        <div className="brand">
          <BrainCircuit size={30} />
          <div>Knowledge Copilot
            <small>Enterprise AI workspace</small>
          </div>
        </div>

        <button className="new-chat"
          disabled={busy}
          onClick={() => setMessages([])}>
          <Plus size={18} /> New conversation
        </button>

        <h4>DOCUMENTS</h4>

        <label className="upload">
          <UploadCloud size={32} />
          <strong>{uploading ? 'Indexing...' : 'Upload PDF'}</strong>
          <small>Maximum 20 MB</small>
          <input type="file" accept=".pdf"
            disabled={uploading}
            onChange={e => {
              upload(e.target.files[0])
              e.target.value = ''
            }} />
        </label>

        <p className="status">{status}</p>

        {documents.map(doc => (
          <div className="document" key={doc.document_id}>
            <FileText size={18} />
            <span>{doc.filename}
              <small>{doc.chunks} chunks indexed</small>
            </span>
          </div>
        ))}

        <div className="stats">
          <Database size={18} />
          {chunks} indexed chunks
        </div>

        <div className="sidebar-footer">
          Ollama · ChromaDB · FastAPI
          <small>Local document processing</small>
        </div>
      </aside>

      <main>
        <header>
          <div>
            <h2>Enterprise Assistant</h2>
            <p>Document-grounded question answering</p>
          </div>
          <span className="local">Local AI</span>
        </header>

        <section className="chat">
          {messages.length === 0 && (
            <div className="welcome">
              <BrainCircuit size={54} />
              <h1>Your knowledge, connected.</h1>
              <p>Upload a PDF and ask questions about its contents.</p>
              <div className="suggestions">
                {[
                  'Summarize the document',
                  'What is the vacation policy?',
                  'What is the annual training budget?'
                ].map(text => (
                  <button key={text}
                    onClick={() => setQuestion(text)}>
                    {text}
                  </button>
                ))}
              </div>
            </div>
          )}

          {messages.map((message, index) => (
            <div key={index} className={`message ${message.role}`}>
              {message.role === 'assistant' && (
                <div className="assistant-label">
                  <Bot size={20} /> Knowledge Copilot
                </div>
              )}

              <p>{message.content}</p>

              {message.sources?.map(source => (
                <details key={source.source_id} className="source">
                  <summary>
                    {source.filename} · Page {source.page}
                  </summary>
                  <p>{source.excerpt}</p>
                </details>
              ))}
            </div>
          ))}

          {busy && (
            <div className="message assistant">
              Searching documents and generating an answer...
            </div>
          )}

          <div ref={bottom} />
        </section>

        <form onSubmit={ask}>
          <input value={question}
            maxLength={2000}
            onChange={e => setQuestion(e.target.value)}
            placeholder="Ask a question about your documents..." />
          <button disabled={busy || !question.trim()}>
            <Send size={20} />
          </button>
        </form>

        <p className="disclaimer">
          AI responses may be inaccurate. Verify against original documents.
        </p>
      </main>
    </div>
  )
}

createRoot(document.getElementById('root')).render(<App />)
