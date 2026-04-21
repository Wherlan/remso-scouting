import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import PitchSVG from './PitchSVG.jsx'
import { useShots } from '../hooks/index.js'
import { Skeleton } from './UI.jsx'

const RESULT_COLORS = {
  Goal: '#22C55E', SavedShot: '#3B82F6', MissedShots: '#EF4444', BlockedShot: '#F59E0B'
}
const FILTERS = [
  { key: 'all', label: 'All Shots' }, { key: 'goals', label: 'Goals Only' },
  { key: 'open_play', label: 'Open Play' }, { key: 'set_pieces', label: 'Set Pieces' },
  { key: 'left_foot', label: 'Left Foot' }, { key: 'right_foot', label: 'Right Foot' },
  { key: 'headers', label: 'Headers' },
]

function ShotCircle({ shot, idx }) {
  const [hovered, setHovered] = useState(false)
  const r = Math.max(4, Math.sqrt(shot.xg) * 28)
  // Scale: x (0-100) → 20..680, y (0-100) → 20..520
  const cx = 20 + (shot.x / 100) * 660
  const cy = 20 + (shot.y / 100) * 500

  return (
    <g>
      <motion.circle
        initial={{ scale: 0, opacity: 0 }}
        animate={{ scale: 1, opacity: 0.78 }}
        transition={{ delay: idx * 0.015, type: 'spring', stiffness: 200 }}
        cx={cx} cy={cy} r={r}
        fill={RESULT_COLORS[shot.result] || '#888'}
        style={{ cursor: 'pointer', transformOrigin: `${cx}px ${cy}px` }}
        onMouseEnter={() => setHovered(true)}
        onMouseLeave={() => setHovered(false)}
      />
      {hovered && (
        <foreignObject x={cx + r + 4} y={cy - 30} width="160" height="70">
          <div style={{
            background: 'var(--bg-overlay)', border: '1px solid var(--border-default)',
            borderRadius: 8, padding: '6px 10px', fontSize: 11, color: 'var(--text-primary)',
            fontFamily: '"IBM Plex Mono"', pointerEvents: 'none', whiteSpace: 'nowrap'
          }}>
            <div style={{ color: RESULT_COLORS[shot.result], fontWeight: 700 }}>{shot.result}</div>
            <div style={{ color: 'var(--text-secondary)' }}>
              {shot.minute}' · {shot.shot_type} · xG {shot.xg.toFixed(2)}
            </div>
            <div style={{ color: 'var(--text-tertiary)', fontSize: 10 }}>{shot.date}</div>
          </div>
        </foreignObject>
      )}
    </g>
  )
}

export default function ShotMap({ teamId }) {
  const [filter, setFilter] = useState('all')
  const { data, loading } = useShots(teamId, filter)

  if (loading) return (
    <div>
      <Skeleton h={44} rounded={10} style={{ marginBottom: 12 }} />
      <Skeleton h={380} rounded={10} />
    </div>
  )

  const { shots = [], summary = {} } = data || {}

  return (
    <div>
      {/* Filter bar */}
      <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', marginBottom: 16 }}>
        {FILTERS.map(f => (
          <button key={f.key} onClick={() => setFilter(f.key)}
            style={{
              padding: '5px 12px', borderRadius: 20, fontSize: 11, cursor: 'pointer', border: 'none',
              fontFamily: '"IBM Plex Mono"', transition: 'all 0.15s',
              background: filter === f.key ? 'var(--interactive)' : 'var(--bg-elevated)',
              color: filter === f.key ? '#000' : 'var(--text-secondary)',
            }}>
            {f.label}
          </button>
        ))}
      </div>

      {/* Pitch */}
      <div style={{ borderRadius: 12, overflow: 'hidden', background: '#0d1f18' }}>
        <PitchSVG width="100%" height={undefined} style={{ width: '100%' }}>
          <AnimatePresence>
            {shots.map((s, i) => <ShotCircle key={s.id || i} shot={s} idx={i} />)}
          </AnimatePresence>
        </PitchSVG>
      </div>

      {/* Legend */}
      <div style={{ display: 'flex', gap: 16, marginTop: 12, flexWrap: 'wrap' }}>
        {Object.entries(RESULT_COLORS).map(([k, c]) => (
          <div key={k} style={{ display: 'flex', alignItems: 'center', gap: 5 }}>
            <div style={{ width: 10, height: 10, borderRadius: '50%', background: c }} />
            <span style={{ fontSize: 11, color: 'var(--text-secondary)', fontFamily: '"IBM Plex Mono"' }}>{k}</span>
          </div>
        ))}
      </div>

      {/* Stats */}
      {summary.total_shots && (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 8, marginTop: 16 }}>
          {[
            [`${summary.shots_on_target} shots on target`, `from ${summary.total_shots} total`],
            [`Total xG: ${summary.total_xg?.toFixed(1)}`, `${summary.goals} goals — ${summary.goals > summary.total_xg ? 'over' : 'under'}performing`],
            [`${Math.round((summary.from_open_play_pct || 0) * 100)}% open play`, `${Math.round((summary.from_set_pieces_pct || 0) * 100)}% set pieces`],
          ].map(([main, sub], i) => (
            <div key={i} style={{ background: 'var(--bg-elevated)', borderRadius: 8, padding: '10px 14px' }}>
              <p style={{ fontFamily: '"IBM Plex Mono"', fontSize: 12, color: 'var(--text-primary)', fontWeight: 600 }}>{main}</p>
              <p style={{ fontSize: 11, color: 'var(--text-secondary)', marginTop: 2 }}>{sub}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
