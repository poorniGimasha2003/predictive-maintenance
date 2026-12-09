import { useRef, useState } from 'react'
import { api } from '../api.js'
import { useLoad } from '../lib/useLoad.js'
import { formatDate } from '../lib/format.js'
import Notice from '../components/Notice.jsx'

export default function Manuals() {
  const { data, error, reload } = useLoad(() => api('/manuals'))
  const [busy, setBusy] = useState('')
  const [message, setMessage] = useState(null)
  const input = useRef(null)

  async function upload(files) {
    setMessage(null)
    for (const file of files) {
      setBusy(file.name)
      try {
        const form = new FormData()
        form.append('file', file)
        const res = await api('/manuals', { method: 'POST', form })
        setMessage({ type: 'success', text: `Added ${res.name}: ${res.pages} page(s), ${res.chunks} sections.` })
      } catch (e) {
        setMessage({ type: 'error', text: `${file.name}: ${e.message}` })
      }
    }
    setBusy('')
    reload()
  }

  async function remove(name) {
    if (!window.confirm(`Remove ${name}? Gearly will stop using it.`)) return
    try {
      await api(`/manuals/${encodeURIComponent(name)}`, { method: 'DELETE' })
      setMessage({ type: 'success', text: `Removed ${name}.` })
      reload()
    } catch (e) {
      setMessage({ type: 'error', text: e.message })
    }
  }

  return (
    <>
      <h1>Manuals</h1>
      <p className="muted">Upload your maintenance manuals here. Gearly answers from these files only.</p>

      <div className="card pad">
          <h2>Upload a manual</h2>
          <p className="muted">PDF, Markdown or text, up to 25 MB. Scanned PDFs need text recognition (OCR) first.</p>
          <button className="btn primary" disabled={!!busy} onClick={() => input.current?.click()}>
            {busy ? `Reading ${busy}...` : 'Choose files'}
          </button>
          <input ref={input} type="file" accept=".pdf,.md,.txt" multiple hidden
                 onChange={(e) => { upload([...e.target.files]); e.target.value = '' }} />
      </div>

      {message && <Notice type={message.type}>{message.text}</Notice>}
      <Notice onRetry={reload}>{error}</Notice>

      <div className="card table-wrap">
        <table>
          <thead><tr><th>File</th><th className="num">Pages</th><th className="num">Sections</th><th>Added</th><th /></tr></thead>
          <tbody>
            {data?.map((m) => (
              <tr key={m.name}>
                <td>{m.name}</td>
                <td className="num">{m.pages || '-'}</td>
                <td className="num">{m.chunks}</td>
                <td>{formatDate(m.uploaded_at)}</td>
                <td className="num"><button className="btn small" onClick={() => remove(m.name)}>Remove</button></td>
              </tr>
            ))}
            {data && data.length === 0 && <tr><td colSpan={5} className="muted">No manuals yet.</td></tr>}
          </tbody>
        </table>
      </div>
    </>
  )
}
