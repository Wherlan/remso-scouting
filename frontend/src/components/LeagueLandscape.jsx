import { useState } from 'react'
import { ScatterChart, Scatter, XAxis, YAxis, CartesianGrid, Tooltip, ReferenceArea, ResponsiveContainer } from 'recharts'
import { motion, AnimatePresence } from 'framer-motion'
import { useLandscape } from '../hooks/index.js'
import { Skeleton } from './UI.jsx'
import { useNavigate } from 'react-router-dom'

const DNA_AXIS_OPTIONS = [
  { key: 'possession_dominance', label: 'Do They Keep the Ball?' },
  { key: 'press_intensity', label: 'How Hard They Press' },
  { key: 'directness', label: 'Long Ball or Short?' },
  { key: 'width_of_attack', label: 'Wide or Central?' },
  { key: 'transition_speed', label: 'Fast on the Counter?' },
  { key: 'set_piece_reliance', label: 'Set Piece Specialists?' },
  { key: 'press_height', label: 'Where They Win It Back' },
  { key: 'defensive_line_height', label: 'How High Is Their Line?' },
]

function CustomDot(props) {
  const { cx, cy, payload } = props
  const [hov, setHov] = useState(false)
  const r = Math.max(14, Math.min(32, (payload.size / 80) * 20 + 12))
  const nav = useNavigate()

  return (
    <g style={{ cursor: 'pointer' }}
      onMouseEnter={() => setHov(true)} onMouseLeave={() => setHov(false)}
      onClick={() => nav(`/team/${payload.id}`)}>
      <circle cx={cx} cy={cy} r={hov ? r + 3 : r}
        fill={payload.color} fillOpacity={0.75}
        stroke={payload.is_drifting ? '#F59E0B' : 'rgba(255,255,255,0.15)'}
        strokeWidth={payload.is_drifting ? 2.5 : 1}
        style={{ transition: 'all 0.2s' }} />
      <text x={cx} y={cy + 4} textAnchor="middle" fontSize="9"
        fill="#fff" fontFamily='"IBM Plex Mono"' fontWeight="700"
        style={{ pointerEvents: 'none' }}>
        {payload.abbr}
      </text>
      {hov && (
        <foreignObject x={cx + r + 4} y={cy - 38} width="190" height="82">
          <div style={{
            background: 'var(--bg-overlay)', border: `1px solid ${payload.color}50`,
            borderRadius: 10, padding: '8px 12px', fontSize: 11, pointerEvents: 'none'
          }}>
            <p style={{ fontWeight: 700, color: payload.color, marginBottom: 2 }}>
              {payload.archetype_icon} {payload.name}
            </p>
            <p style={{ color: 'var(--text-secondary)', fontSize: 10, marginBottom: 4 }}>
              {payload.archetype_label}
            </p>
            {payload.is_drifting && (
              <p style={{ color: '#F59E0B', fontSize: 10 }}>⚠ Style shifting</p>
            )}
            <p style={{ color: 'var(--interactive)', fontSize: 10, marginTop: 2 }}>Click to view profile →</p>
          </div>
        </foreignObject>
      )}
    </g>
  )
}

function Select({ value, onChange, options }) {
  return (
    <select value={value} onChange={e => onChange(e.target.value)}
      style={{
        background: 'var(--bg-elevated)', border: '1px solid var(--border-default)',
        color: 'var(--text-primary)', borderRadius: 8, padding: '6px 10px',
        fontSize: 12, fontFamily: '"IBM Plex Mono"', cursor: 'pointer', outline: 'none'
      }}>
      {options.map(o => <option key={o.key} value={o.key}>{o.label}</option>)}
    </select>
  )
}

export default function LeagueLandscape({ league = 'premier-league' }) {
  const [xAxis, setXAxis] = useState('possession_dominance')
  const [yAxis, setYAxis] = useState('press_intensity')
  const [sizeMetric] = useState('goals_for')
  const { data, loading } = useLandscape(league, xAxis, yAxis, sizeMetric)

  if (loading) return <Skeleton h={480} />

  const teams = data?.teams || []

  return (
    <div>
      {/* Controls */}
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 12, marginBottom: 16, alignItems: 'center' }}>
        <div>
          <label style={{ fontSize: 10, color: 'var(--text-tertiary)', fontFamily: '"IBM Plex Mono"', display: 'block', marginBottom: 3 }}>HORIZONTAL</label>
          <Select value={xAxis} onChange={setXAxis} options={DNA_AXIS_OPTIONS} />
        </div>
        <div>
          <label style={{ fontSize: 10, color: 'var(--text-tertiary)', fontFamily: '"IBM Plex Mono"', display: 'block', marginBottom: 3 }}>VERTICAL</label>
          <Select value={yAxis} onChange={setYAxis} options={DNA_AXIS_OPTIONS} />
        </div>
        <div style={{ marginLeft: 'auto', fontSize: 11, color: 'var(--text-tertiary)' }}>
          Circle size = Goals scored · <span style={{ color: '#F59E0B' }}>⚠ gold ring</span> = style shifting
        </div>
      </div>

      {/* Chart */}
      <div style={{ background: 'var(--bg-surface)', borderRadius: 12, padding: 16, border: '1px solid var(--border-subtle)' }}>
        <ResponsiveContainer width="100%" height={420}>
          <ScatterChart margin={{ top: 20, right: 40, bottom: 40, left: 20 }}>
            {/* Archetype zone overlays */}
            <ReferenceArea x1={0} x2={40} y1={60} y2={100} fill="#EF4444" fillOpacity={0.04} />
            <ReferenceArea x1={60} x2={100} y1={60} y2={100} fill="#3B82F6" fillOpacity={0.04} />
            <ReferenceArea x1={0} x2={40} y1={0} y2={40} fill="#6B7280" fillOpacity={0.04} />
            <ReferenceArea x1={60} x2={100} y1={0} y2={40} fill="#F59E0B" fillOpacity={0.04} />

            <CartesianGrid stroke="var(--border-subtle)" strokeDasharray="3 3" />
            <XAxis type="number" dataKey="x" domain={[0, 100]} name={xAxis}
              tick={{ fill: 'var(--text-tertiary)', fontSize: 10 }}
              label={{ value: DNA_AXIS_OPTIONS.find(o => o.key === xAxis)?.label || xAxis, position: 'insideBottom', offset: -10, fill: 'var(--text-secondary)', fontSize: 11 }} />
            <YAxis type="number" dataKey="y" domain={[0, 100]} name={yAxis}
              tick={{ fill: 'var(--text-tertiary)', fontSize: 10 }}
              label={{ value: DNA_AXIS_OPTIONS.find(o => o.key === yAxis)?.label || yAxis, angle: -90, position: 'insideLeft', fill: 'var(--text-secondary)', fontSize: 11 }} />

            <Scatter data={teams} shape={<CustomDot />} isAnimationActive={false} />
          </ScatterChart>
        </ResponsiveContainer>
      </div>

      {/* Legend */}
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 12, marginTop: 14 }}>
        {[
          { color: '#EF4444', label: 'The Hunters zone' }, { color: '#3B82F6', label: 'The Dominators zone' },
          { color: '#6B7280', label: 'The Fortress zone' }, { color: '#F59E0B', label: 'Counter-Punchers zone' },
        ].map(({ color, label }) => (
          <div key={label} style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
            <div style={{ width: 12, height: 12, borderRadius: 3, background: color, opacity: 0.5 }} />
            <span style={{ fontSize: 11, color: 'var(--text-tertiary)' }}>{label}</span>
          </div>
        ))}
      </div>
    </div>
  )
}
