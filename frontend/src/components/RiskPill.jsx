export default function RiskPill({ status, label }) {
  return <span className={`pill ${status}`}>{label}</span>
}
