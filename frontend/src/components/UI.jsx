import { getArchetype } from '../utils/archetypeConfig.js'

export function ArchetypeBadge({ archetypeId, label, icon, color, size = 'sm' }) {
  const arch = archetypeId ? getArchetype(archetypeId) : { label: label || '', icon: icon || '', color: color || '#888' }
  const sz = size === 'lg' ? { fontSize: 13, padding: '5px 12px' } : { fontSize: 11, padding: '3px 9px' }
  return (
    <span style={{
      background: `${arch.color}18`, color: arch.color,
      border: `1px solid ${arch.color}40`, borderRadius: 6,
      fontFamily: '"IBM Plex Mono", monospace', letterSpacing: '0.06em',
      textTransform: 'uppercase', whiteSpace: 'nowrap', display: 'inline-flex', alignItems: 'center', gap: 4,
      ...sz
    }}>
      {arch.icon} {arch.label}
    </span>
  )
}

export function FormStrip({ results = [] }) {
  const colors = { W: '#22C55E', D: '#F59E0B', L: '#EF4444' }
  const last5 = results.slice(-5)
  return (
    <div style={{ display: 'flex', gap: 4 }}>
      {last5.map((r, i) => (
        <span key={i} style={{
          display: 'inline-flex', alignItems: 'center', justifyContent: 'center',
          width: 22, height: 22, borderRadius: '50%', background: colors[r] || '#333',
          fontSize: 10, fontFamily: '"IBM Plex Mono"', color: '#000', fontWeight: 700
        }}>{r}</span>
      ))}
    </div>
  )
}

export function Skeleton({ h = 20, w = '100%', rounded = 8 }) {
  return <div className="skeleton" style={{ height: h, width: w, borderRadius: rounded }} />
}

export function StatBox({ label, value, caption, color }) {
  return (
    <div style={{ background: 'var(--bg-surface)', border: '1px solid var(--border-default)', borderRadius: 12, padding: 20 }}>
      <p style={{ color: 'var(--text-secondary)', fontSize: 11, textTransform: 'uppercase', letterSpacing: '0.08em', marginBottom: 4 }}>{label}</p>
      <p style={{ fontFamily: '"Bebas Neue"', fontSize: 42, color: color || 'var(--text-primary)', lineHeight: 1 }}>{value}</p>
      {caption && <p style={{ color: 'var(--text-secondary)', fontSize: 12, marginTop: 6 }}>{caption}</p>}
    </div>
  )
}

export function DriftPill({ status }) {
  const stable = status !== 'drifting'
  return (
    <span style={{
      display: 'inline-flex', alignItems: 'center', gap: 5, padding: '3px 10px', borderRadius: 20,
      fontSize: 11, fontFamily: '"IBM Plex Mono"',
      background: stable ? '#22C55E18' : '#F59E0B18',
      color: stable ? '#22C55E' : '#F59E0B',
      border: `1px solid ${stable ? '#22C55E' : '#F59E0B'}40`
    }}>
      <span style={{ width: 6, height: 6, borderRadius: '50%', background: stable ? '#22C55E' : '#F59E0B', display: 'inline-block' }} />
      {stable ? 'Style Stable' : 'Style Shifting ⚠'}
    </span>
  )
}

export function SectionHeading({ title, sub }) {
  return (
    <div style={{ marginBottom: 20 }}>
      <h2 style={{ fontFamily: '"Bebas Neue"', fontSize: 28, letterSpacing: 2, color: 'var(--text-primary)' }}>{title}</h2>
      {sub && <p style={{ color: 'var(--text-secondary)', fontSize: 13, marginTop: 2 }}>{sub}</p>}
    </div>
  )
}

export function Card({ children, style = {}, className = '' }) {
  return (
    <div className={`glass-card ${className}`} style={{ padding: 20, ...style }}>
      {children}
    </div>
  )
}

export function ClashRatingBar({ rating }) {
  const pct = (rating / 10) * 100
  const color = rating > 7 ? '#EF4444' : rating > 4 ? '#F59E0B' : '#22C55E'
  const label = rating > 7 ? 'Completely different approaches' : rating > 4 ? 'Notable style differences' : 'Similar playing styles'
  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 6 }}>
        <span style={{ fontSize: 12, color: 'var(--text-secondary)' }}>How different do these teams play?</span>
        <span style={{ fontFamily: '"Bebas Neue"', fontSize: 24, color }}>{rating}/10</span>
      </div>
      <div style={{ height: 6, background: 'var(--bg-elevated)', borderRadius: 3, overflow: 'hidden' }}>
        <div style={{ height: '100%', width: `${pct}%`, background: color, borderRadius: 3, transition: 'width 0.8s ease' }} />
      </div>
      <p style={{ fontSize: 11, color: 'var(--text-tertiary)', marginTop: 4, fontFamily: '"IBM Plex Mono"' }}>{label}</p>
    </div>
  )
}
