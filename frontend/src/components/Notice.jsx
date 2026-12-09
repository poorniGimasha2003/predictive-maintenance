export default function Notice({ type = 'error', children, onRetry }) {
  if (!children) return null
  return (
    <div className={`notice ${type}`} role={type === 'error' ? 'alert' : 'status'}>
      <span>{children}</span>
      {onRetry && <button className="btn small" onClick={onRetry}>Try again</button>}
    </div>
  )
}
