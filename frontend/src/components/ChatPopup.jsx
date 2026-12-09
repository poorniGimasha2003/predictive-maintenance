import { useEffect, useRef, useState } from 'react'
import { HelpCircle } from 'lucide-react'
import { api } from '../api.js'
import { BOT_NAME, BOT_TITLE } from '../brand.js'
import Answer from './Answer.jsx'

// "MM-03 Power and Overstrain Safety.pdf" -> "Power and Overstrain Safety"
const niceName = (file) => file.replace(/\.[a-z]+$/i, '').replace(/^MM-\d+\s+/, '')

function sourceTags(sources = []) {
  const seen = new Set()
  const tags = []
  for (const s of sources) {
    const label = `${niceName(s.source)}${s.page ? ` · page ${s.page}` : ''}`
    if (!seen.has(label)) { seen.add(label); tags.push(label) }
  }
  return tags
}

// Short guide for someone who has never used an AI chat.
function Guide({ onClose }) {
  return (
    <div className="guide">
      <strong>New to AI chat? It's easy.</strong>
      <ol>
        <li><b>Ask in plain words</b>, like you would ask a colleague. Short questions work best.</li>
        <li><b>Tap a blue question</b> below, or type your own and press Send.</li>
        <li><b>Follow the steps.</b> {BOT_NAME} replies with numbered steps from your manuals and shows where they came from.</li>
      </ol>
      <p className="small muted">
        Good to know: {BOT_NAME} only knows what is in your uploaded manuals. If it can't find an answer, it will say so.
        If a machine is unsafe, stop it first and follow your safety rules.
      </p>
      {onClose && <button className="btn small" onClick={onClose}>Got it</button>}
    </div>
  )
}

// Floating assistant for one machine. Opens by itself when the machine is high risk.
export default function ChatPopup({ machine }) {
  const [open, setOpen] = useState(machine.status === 'critical')
  const [guide, setGuide] = useState(true)
  const [messages, setMessages] = useState([])
  const [text, setText] = useState('')
  const [busy, setBusy] = useState(false)
  const end = useRef(null)

  // pop up when a machine becomes high risk (for example after its readings are edited)
  useEffect(() => { if (machine.status === 'critical') setOpen(true) }, [machine.status, machine.updated_at])
  useEffect(() => { end.current?.scrollIntoView?.({ block: 'end' }) }, [messages, busy, open, guide])

  const risky = machine.status === 'critical'
  const suggestions = [
    ...machine.reasons.slice(0, 2).map((r) => `What should I do about: ${r.title}?`),
    'When should the cutting tool be replaced?',
  ].slice(0, 3)

  async function ask(question) {
    const q = question.trim()
    if (q.length < 2 || busy) return
    setText('')
    setGuide(false)
    setBusy(true)
    setMessages((m) => [...m, { from: 'me', text: q }])
    try {
      const res = await api('/chat', { method: 'POST', body: { question: q, machine_id: machine.id } })
      setMessages((m) => [...m, { from: 'bot', text: res.answer, sources: res.sources }])
    } catch (err) {
      setMessages((m) => [...m, { from: 'bot', text: err.message, error: true }])
    } finally {
      setBusy(false)
    }
  }

  if (!open) {
    return (
      <button className={`chat-button ${risky ? 'urgent' : ''}`} onClick={() => setOpen(true)}>
        <span className="avatar small-avatar" aria-hidden="true">{BOT_NAME[0]}</span> {BOT_TITLE}
      </button>
    )
  }

  return (
    <section className="chat" aria-label={BOT_TITLE}>
      <header>
        <span className="avatar" aria-hidden="true">{BOT_NAME[0]}</span>
        <div className="grow">
          <strong>{BOT_TITLE}</strong>
          <div className="small muted">Your maintenance assistant</div>
        </div>
        <button className="icon-btn" onClick={() => setGuide((g) => !g)} aria-label="How does this work?" title="How does this work?">
          <HelpCircle size={20} />
        </button>
        <button className="btn small" onClick={() => setOpen(false)} aria-label="Close chat">Close</button>
      </header>

      <div className="chat-body">
        <div className="msg bot">
          <div className="bubble">
            Hi, I'm {BOT_NAME}. {risky
              ? <><strong>{machine.name} is likely to fail.</strong> Ask me what to do, and I'll find the steps in your maintenance manuals.</>
              : <>Ask me how to look after {machine.name}. I answer from your maintenance manuals.</>}
          </div>
        </div>

        {guide && <Guide onClose={messages.length > 0 ? () => setGuide(false) : null} />}

        {messages.length === 0 && (
          <div className="suggest">
            {suggestions.map((s) => <button key={s} className="chip" onClick={() => ask(s)}>{s}</button>)}
          </div>
        )}

        {messages.map((m, i) => (
          <div key={i} className={`msg ${m.from} ${m.error ? 'error' : ''}`}>
            {m.from === 'me' ? <div className="bubble">{m.text}</div> : (
              <div className="bubble">
                {m.error ? m.text : <Answer text={m.text} />}
                {sourceTags(m.sources).length > 0 && (
                  <div className="sources-row">
                    <span className="small muted">From the manuals:</span>
                    {sourceTags(m.sources).map((t) => <span key={t} className="tag">{t}</span>)}
                  </div>
                )}
              </div>
            )}
          </div>
        ))}

        {busy && <div className="msg bot"><div className="bubble typing" aria-label={`${BOT_NAME} is typing`}><i /><i /><i /></div></div>}
        <div ref={end} />
      </div>

      <form className="chat-input" onSubmit={(e) => { e.preventDefault(); ask(text) }}>
        <input value={text} maxLength={500} onChange={(e) => setText(e.target.value)} placeholder={`Type your question for ${BOT_NAME}`} aria-label="Your question" />
        <button className="btn primary" disabled={busy || text.trim().length < 2}>Send</button>
      </form>
    </section>
  )
}
