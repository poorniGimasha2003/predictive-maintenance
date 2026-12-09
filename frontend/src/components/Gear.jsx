// A decorative gear. Size, position and speed come from CSS (see .bg-gear in app.css).
export default function Gear({ className = '', style }) {
  const teeth = Array.from({ length: 12 }, (_, i) => (
    <rect key={i} x="-5" y="-47" width="10" height="14" rx="2.5" transform={`rotate(${i * 30})`} />
  ))
  return (
    <svg className={`bg-gear ${className}`} style={style} viewBox="-50 -50 100 100" aria-hidden="true">
      <g fill="currentColor">
        {teeth}
        <path fillRule="evenodd" d="M0 -37 a37 37 0 1 0 0.01 0 Z M0 -14 a14 14 0 1 1 -0.01 0 Z" />
      </g>
    </svg>
  )
}
