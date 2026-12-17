import { useEffect, useRef, useState } from 'react'
import { ArrowUpRight, MessageCircle, Send, X } from 'lucide-react'
import { api } from '../services/api'
import { useApp } from '../services/context'
import { sensitiveInput } from '../services/fields'

export default function ChatWidget() {
  const { t, local, lang, chatScheme, setChatScheme, tx, catalog } = useApp()
  const [messages, setMessages] = useState([])
  const [query, setQuery] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const launcher = useRef(null)
  const input = useRef(null)
  useEffect(() => {
    if (chatScheme !== null) input.current?.focus()
  }, [chatScheme])

  function close() {
    setChatScheme(null)
    launcher.current?.focus()
  }

  async function ask(text) {
    const value = text.trim()
    if (!value || busy) return
    setError('')
    if (sensitiveInput(value)) {
      setError(
        local(
          'Remove identification, account, and verification numbers.',
          'पहचान, खाता और सत्यापन नंबर हटाएँ।',
        ),
      )
      return
    }
    setQuery('')
    setBusy(true)
    setMessages((previous) => [...previous, { question: value }])
    try {
      const response = await api('/assistant', {
        method: 'POST',
        body: { text: value, language: lang, scheme_id: chatScheme || null },
      })
      setMessages((previous) =>
        previous.map((message, index) =>
          index === previous.length - 1 ? { ...message, response } : message,
        ),
      )
    } catch (problem) {
      setError(problem.message)
    } finally {
      setBusy(false)
    }
  }

  const suggestions = chatScheme
    ? [
        local('What documents are required?', 'कौन से दस्तावेज़ चाहिए?'),
        local('How to apply?', 'आवेदन कैसे करें?'),
      ]
    : [local('Find scholarships', 'छात्रवृत्ति खोजें'), local('Find farmer schemes', 'किसान योजनाएँ खोजें')]

  return (
    <>
      <button
        className="chat-launch primary"
        ref={launcher}
        onClick={() => setChatScheme(chatScheme === null ? '' : null)}
        aria-expanded={chatScheme !== null}
        aria-controls="assistant-panel"
      >
        <MessageCircle size={22} />
        <span>{t('chat')}</span>
      </button>
      {chatScheme !== null && (
        <aside
          id="assistant-panel"
          className="chat-panel"
          aria-label={t('chat')}
          onKeyDown={(event) => {
            if (event.key === 'Escape') close()
          }}
        >
          <div className="section-heading">
            <h2>{t('chat')}</h2>
            <button
              className="icon-button"
              aria-label={local('Close assistant', 'सहायक बंद करें')}
              onClick={close}
            >
              <X size={20} />
            </button>
          </div>
          {chatScheme && <p>{tx(catalog.find((row) => row.id === chatScheme)?.name)}</p>}
          <p className="muted">
            {local('Ask about schemes listed in SchemeSathi.', 'स्कीमसाथी में सूचीबद्ध योजनाओं के बारे में पूछें।')}
          </p>
          <div className="row wrap">
            {suggestions.map((question) => (
              <button key={question} disabled={busy} onClick={() => ask(question)}>
                {question}
              </button>
            ))}
          </div>
          <div className="chat-messages" role="log" aria-live="polite">
            {messages.map((message, index) => (
              <div key={index}>
                <p className="chat-question">{message.question}</p>
                {message.response && (
                  <div className="chat-answer">
                    <p>{message.response.answer}</p>
                    {message.response.sources.length ? (
                      message.response.sources.map((source) => (
                        <a key={source.id} href={source.url} target="_blank" rel="noreferrer">
                          {source.name} <ArrowUpRight size={14} />
                        </a>
                      ))
                    ) : (
                      <a href={message.response.official_directory} target="_blank" rel="noreferrer">
                        myScheme <ArrowUpRight size={14} />
                      </a>
                    )}
                  </div>
                )}
              </div>
            ))}
            {busy && <p role="status">{t('loading')}</p>}
            {error && (
              <p className="error" role="alert">
                {error}
              </p>
            )}
          </div>
          <form
            className="row"
            onSubmit={(event) => {
              event.preventDefault()
              ask(query)
            }}
          >
            <input
              ref={input}
              aria-label={t('chat')}
              value={query}
              maxLength={500}
              onChange={(event) => setQuery(event.target.value)}
            />
            <button
              className="primary icon-button"
              aria-label={t('send')}
              disabled={busy || !query.trim()}
            >
              <Send size={18} />
            </button>
          </form>
        </aside>
      )}
    </>
  )
}
