// Shows an assistant answer as clear steps instead of one block of text.
const NOT_FOUND = "can't find this in the manuals"

function inline(text) {
  // **bold** -> <strong>
  return text.split(/(\*\*[^*]+\*\*)/g).map((part, i) =>
    part.startsWith('**') && part.endsWith('**') ? <strong key={i}>{part.slice(2, -2)}</strong> : part,
  )
}

export function parseAnswer(text) {
  const intro = []
  const steps = []
  const outro = []
  let afterBlank = false
  for (const raw of text.split('\n')) {
    const line = raw.trim()
    if (!line) { afterBlank = true; continue }
    const m = line.match(/^(?:step\s*)?\d+\s*[.):]\s*(.+)$/i)
    if (m) { steps.push(m[1]); afterBlank = false }
    else if (steps.length === 0) intro.push(line)
    else if (afterBlank) outro.push(line)                    // a closing note after the steps
    else if (outro.length) outro.push(line)
    else steps[steps.length - 1] += ' ' + line                // wrapped line belongs to the last step
  }
  return { intro, steps, outro }
}

export default function Answer({ text }) {
  if (text.toLowerCase().includes(NOT_FOUND)) {
    return <div className="answer-note">{text}</div>
  }
  const { intro, steps, outro } = parseAnswer(text)
  return (
    <div className="answer">
      {intro.map((p, i) => <p key={i}>{inline(p)}</p>)}
      {steps.length > 0 && (
        <ol className="steps">
          {steps.map((s, i) => (
            <li key={i} className={i === 0 ? 'step first' : 'step'}>
              <span className="num-badge">{i + 1}</span>
              <div>
                {i === 0 && steps.length > 1 && <div className="do-first">Do this first</div>}
                {inline(s)}
              </div>
            </li>
          ))}
        </ol>
      )}
      {outro.map((p, i) => <p key={i} className="outro">{inline(p)}</p>)}
    </div>
  )
}
