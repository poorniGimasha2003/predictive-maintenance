import { APP_NAME } from '../brand.js'

// A gear with a heartbeat line: machines, and keeping them healthy.
export function LogoMark({ size = 36 }) {
  const teeth = [0, 45].map((deg) => (
    <g key={deg} transform={`rotate(${deg})`}>
      <rect x="-3" y="-17" width="6" height="7" rx="1.5" />
      <rect x="-3" y="10" width="6" height="7" rx="1.5" />
      <rect x="-17" y="-3" width="7" height="6" rx="1.5" />
      <rect x="10" y="-3" width="7" height="6" rx="1.5" />
    </g>
  ))
  return (
    <svg width={size} height={size} viewBox="0 0 48 48" role="img" aria-label={`${APP_NAME} logo`}>
      <defs>
        <linearGradient id="mm-grad" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#14b8a6" />
          <stop offset="1" stopColor="#0b6e8a" />
        </linearGradient>
      </defs>
      <rect width="48" height="48" rx="12" fill="url(#mm-grad)" />
      <g fill="#fff" transform="translate(24 24)"><circle r="12" />{teeth}</g>
      <path d="M14 25h6l2.6-6.5 4 12.5 2.8-6H34" fill="none" stroke="#0b6e8a" strokeWidth="2.6" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  )
}

export default function Logo({ size = 36, light = false }) {
  return (
    <span className={`logo ${light ? 'light' : ''}`}>
      <LogoMark size={size} />
      <span className="wordmark">Machine<b>Mate</b></span>
    </span>
  )
}
