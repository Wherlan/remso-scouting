import { useMemo } from 'react'
import { DNA_AXES, getArchetype } from '../utils/archetypeConfig.js'

const W = 320, H = 320, CX = 160, CY = 160, R = 120
const N = DNA_AXES.length
const ANGLES = DNA_AXES.map((_, i) => (i / N) * 2 * Math.PI - Math.PI / 2)

function polar(angle, r) {
  return [CX + r * Math.cos(angle), CY + r * Math.sin(angle)]
}

function dnaToPoints(dna, scale = 1) {
  return DNA_AXES.map(({ key }, i) => {
    const val = (dna?.[key] ?? 50) / 100
    const [x, y] = polar(ANGLES[i], val * R * scale)
    return `${x},${y}`
  }).join(' ')
}

export default function TacticalRadar({ dna, seasonAvg, archetypeId, size = 320 }) {
  const arch = getArchetype(archetypeId)
  const scale = size / W

  const gridLevels = [0.25, 0.5, 0.75, 1]

  const gridPoly = (level) =>
    DNA_AXES.map((_, i) => polar(ANGLES[i], R * level).join(',')).join(' ')

  const currentPoints = useMemo(() => dnaToPoints(dna), [dna])
  const avgPoints = useMemo(() => seasonAvg ? dnaToPoints(seasonAvg) : null, [seasonAvg])

  return (
    <svg viewBox={`0 0 ${W} ${H}`} width={size} height={size} style={{ overflow: 'visible' }}>
      {/* Grid polygons */}
      {gridLevels.map(l => (
        <polygon key={l} points={gridPoly(l)}
          fill="none" stroke="var(--border-subtle)" strokeWidth="1" />
      ))}
      {/* Axis spokes */}
      {ANGLES.map((a, i) => {
        const [x, y] = polar(a, R)
        return <line key={i} x1={CX} y1={CY} x2={x} y2={y} stroke="var(--border-subtle)" strokeWidth="1" />
      })}

      {/* Season avg outline */}
      {avgPoints && (
        <polygon points={avgPoints} fill="none" stroke="var(--text-tertiary)"
          strokeWidth="1.5" strokeDasharray="4 3" opacity="0.6" />
      )}

      {/* Current DNA filled */}
      {dna && (
        <>
          <polygon points={currentPoints} fill={arch.color} fillOpacity="0.18"
            stroke={arch.color} strokeWidth="2" />
          {DNA_AXES.map(({ key }, i) => {
            const val = (dna[key] ?? 50) / 100
            const [x, y] = polar(ANGLES[i], val * R)
            return <circle key={key} cx={x} cy={y} r="4" fill={arch.color} />
          })}
        </>
      )}

      {/* Axis labels */}
      {DNA_AXES.map(({ short }, i) => {
        const [x, y] = polar(ANGLES[i], R + 18)
        const anchor = x < CX - 5 ? 'end' : x > CX + 5 ? 'start' : 'middle'
        return (
          <text key={i} x={x} y={y + 4} textAnchor={anchor}
            fontSize="9" fill="var(--text-tertiary)" fontFamily='"IBM Plex Mono"'>
            {short}
          </text>
        )
      })}
    </svg>
  )
}
