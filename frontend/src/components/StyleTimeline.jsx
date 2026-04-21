import { useState } from 'react'
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ReferenceLine, ResponsiveContainer } from 'recharts'
import { DNA_AXES, getArchetype } from '../utils/archetypeConfig.js'
import { Skeleton } from './UI.jsx'

const AXIS_COLORS = {
  press_intensity: '#EF4444', press_height: '#F97316', possession_dominance: '#3B82F6',
  directness: '#F59E0B', width_of_attack: '#10B981', transition_speed: '#8B5CF6',
  defensive_line_height: '#EC4899', set_piece_reliance: '#6B7280'
}

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null
  return (
    <div style={{
      background: 'var(--bg-overlay)', border: '1px solid var(--border-default)',
      borderRadius: 10, padding: '10px 14px', fontSize: 12
    }}>
      <p style={{ color: 'var(--text-secondary)', marginBottom: 6, fontFamily: '"IBM Plex Mono"' }}>GW {label}</p>
      {payload.map(p => (
        <p key={p.dataKey} style={{ color: p.color, marginBottom: 2 }}>
          {DNA_AXES.find(a => a.key === p.dataKey)?.short}: <strong>{Math.round(p.value)}</strong>
        </p>
      ))}
    </div>
  )
}

export default function StyleTimeline({ vectors = [], managerEras = [], loading }) {
  const [axes, setAxes] = useState(['press_intensity', 'possession_dominance'])

  if (loading) return <Skeleton h={260} />

  const data = vectors.map(v => ({
    gw: v.gameweek,
    ...Object.fromEntries(DNA_AXES.map(a => [a.key, Math.round(v[a.key] || 50)]))
  }))

  // Manager change gameweeks (approximate from date)
  const firstGW = vectors[0]?.match_date
  const managerLines = managerEras.slice(1).map(era => {
    const startDate = new Date(era.start_date)
    const matchIdx = vectors.findIndex(v => new Date(v.match_date) >= startDate)
    return { gw: matchIdx > 0 ? vectors[matchIdx].gameweek : null, name: era.manager_name }
  }).filter(m => m.gw)

  const toggleAxis = (key) => {
    setAxes(prev => prev.includes(key) ? prev.filter(k => k !== key) : [...prev, key].slice(-3))
  }

  return (
    <div>
      {/* Axis selector */}
      <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', marginBottom: 16 }}>
        {DNA_AXES.map(({ key, short }) => (
          <button key={key} onClick={() => toggleAxis(key)}
            style={{
              padding: '4px 10px', borderRadius: 20, fontSize: 10, cursor: 'pointer',
              border: `1px solid ${axes.includes(key) ? AXIS_COLORS[key] : 'var(--border-default)'}`,
              background: axes.includes(key) ? `${AXIS_COLORS[key]}20` : 'transparent',
              color: axes.includes(key) ? AXIS_COLORS[key] : 'var(--text-tertiary)',
              fontFamily: '"IBM Plex Mono"', transition: 'all 0.15s'
            }}>
            {short}
          </button>
        ))}
      </div>

      <ResponsiveContainer width="100%" height={240}>
        <AreaChart data={data} margin={{ top: 5, right: 10, bottom: 5, left: -20 }}>
          <defs>
            {axes.map(key => (
              <linearGradient key={key} id={`grad-${key}`} x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor={AXIS_COLORS[key]} stopOpacity={0.3} />
                <stop offset="95%" stopColor={AXIS_COLORS[key]} stopOpacity={0} />
              </linearGradient>
            ))}
          </defs>
          <CartesianGrid stroke="var(--border-subtle)" strokeDasharray="3 3" />
          <XAxis dataKey="gw" tick={{ fill: 'var(--text-tertiary)', fontSize: 10 }}
            label={{ value: 'Gameweek', position: 'insideBottomRight', fill: 'var(--text-tertiary)', fontSize: 10 }} />
          <YAxis domain={[0, 100]} tick={{ fill: 'var(--text-tertiary)', fontSize: 10 }} />
          <Tooltip content={<CustomTooltip />} />

          {managerLines.map(m => (
            <ReferenceLine key={m.name} x={m.gw} stroke="var(--text-tertiary)"
              strokeDasharray="4 3" label={{ value: m.name.split(' ').pop(), fill: 'var(--text-tertiary)', fontSize: 9, position: 'insideTopRight' }} />
          ))}

          {axes.map(key => (
            <Area key={key} type="monotone" dataKey={key}
              stroke={AXIS_COLORS[key]} strokeWidth={2}
              fill={`url(#grad-${key})`} dot={false} activeDot={{ r: 5 }} />
          ))}
        </AreaChart>
      </ResponsiveContainer>
    </div>
  )
}
