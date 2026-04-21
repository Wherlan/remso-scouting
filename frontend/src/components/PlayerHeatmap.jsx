import { useState } from 'react'
import { motion } from 'framer-motion'
import PitchSVG from './PitchSVG.jsx'
import { getArchetype } from '../utils/archetypeConfig.js'

function buildHeatGrid(touches, cols = 20, rows = 13) {
  const grid = Array(rows).fill(null).map(() => Array(cols).fill(0))
  touches.forEach(({ x, y }) => {
    const col = Math.min(cols - 1, Math.max(0, Math.floor((x / 100) * cols)))
    const row = Math.min(rows - 1, Math.max(0, Math.floor((y / 100) * rows)))
    grid[row][col]++
  })
  return grid
}

function PlayerDot({ player, archColor, onSelect, selected }) {
  const [hov, setHov] = useState(false)
  // Map avg_x (0-100 forward) to SVG x (20-680), avg_y to SVG y (20-520)
  const cx = 20 + (player.avg_x / 100) * 660
  const cy = 20 + (player.avg_y / 100) * 500

  return (
    <g style={{ cursor: 'pointer' }} onClick={() => onSelect(player)}
      onMouseEnter={() => setHov(true)} onMouseLeave={() => setHov(false)}>
      <circle cx={cx} cy={cy} r={selected ? 18 : 14}
        fill={selected ? archColor : '#1A2236'}
        stroke={archColor} strokeWidth={selected ? 2.5 : 1.5}
        style={{ transition: 'all 0.2s' }} />
      <text x={cx} y={cy + 4} textAnchor="middle" fontSize="10"
        fill={selected ? '#000' : archColor} fontFamily='"IBM Plex Mono"' fontWeight="700">
        {player.shirt}
      </text>
      {/* Name label */}
      <text x={cx} y={cy + 26} textAnchor="middle" fontSize="8"
        fill="var(--text-secondary)" fontFamily="Sora">
        {player.name.split(' ').pop()}
      </text>
      {/* Hover tooltip */}
      {hov && (
        <foreignObject x={cx + 18} y={cy - 24} width="140" height="56">
          <div style={{
            background: 'var(--bg-overlay)', border: '1px solid var(--border-default)',
            borderRadius: 8, padding: '6px 10px', fontSize: 11, pointerEvents: 'none'
          }}>
            <div style={{ fontWeight: 600, color: 'var(--text-primary)' }}>{player.name}</div>
            <div style={{ color: 'var(--text-secondary)', fontFamily: '"IBM Plex Mono"', fontSize: 10 }}>
              {player.position} · Rating {player.rating}
            </div>
          </div>
        </foreignObject>
      )}
    </g>
  )
}

function HeatmapOverlay({ touches, archColor }) {
  if (!touches?.length) return null
  const grid = buildHeatGrid(touches)
  const max = Math.max(...grid.flat(), 1)
  const cellW = 660 / 20, cellH = 500 / 13

  return (
    <g>
      {grid.map((row, ri) =>
        row.map((density, ci) => {
          if (!density) return null
          const opacity = (density / max) * 0.82
          return (
            <motion.rect key={`${ri}-${ci}`}
              initial={{ opacity: 0 }} animate={{ opacity }}
              transition={{ delay: 0.3 + (ri * 20 + ci) * 0.002 }}
              x={20 + ci * cellW} y={20 + ri * cellH}
              width={cellW} height={cellH}
              fill={archColor} rx={2} />
          )
        })
      )}
    </g>
  )
}

export default function PlayerHeatmap({ teamData, archColor = '#3B82F6' }) {
  const [mode, setMode] = useState('formation') // 'formation' | 'heatmap'
  const [selectedPlayer, setSelectedPlayer] = useState(null)

  const players = teamData?.players || []
  const heatmapData = selectedPlayer
    ? { touches: teamData?.selected_player_heatmap?.touches || [], label: teamData?.selected_player_heatmap?.territory_label }
    : teamData?.selected_player_heatmap

  const handleSelect = (player) => {
    setSelectedPlayer(player)
    setMode('heatmap')
  }

  return (
    <div>
      {/* Mode toggle */}
      <div style={{ display: 'flex', gap: 8, marginBottom: 16 }}>
        {['formation', 'heatmap'].map(m => (
          <button key={m} onClick={() => setMode(m)}
            style={{
              padding: '5px 16px', borderRadius: 20, fontSize: 12, cursor: 'pointer',
              border: 'none', fontFamily: '"IBM Plex Mono"', transition: 'all 0.15s',
              background: mode === m ? archColor : 'var(--bg-elevated)',
              color: mode === m ? '#000' : 'var(--text-secondary)',
            }}>
            {m === 'formation' ? '📐 Formation' : '🔥 Heatmap'}
          </button>
        ))}
      </div>

      {/* Pitch */}
      <div style={{ borderRadius: 12, overflow: 'hidden' }}>
        <PitchSVG width="100%" height={undefined}>
          {mode === 'heatmap' && heatmapData && (
            <HeatmapOverlay touches={heatmapData.touches} archColor={archColor} />
          )}
          {players.map(p => (
            <PlayerDot key={p.name} player={p} archColor={archColor}
              onSelect={handleSelect} selected={selectedPlayer?.name === p.name} />
          ))}
        </PitchSVG>
      </div>

      {/* Player strip */}
      <div className="scrollbar-hide" style={{ display: 'flex', gap: 8, overflowX: 'auto', marginTop: 12, paddingBottom: 4 }}>
        {players.map(p => (
          <button key={p.name} onClick={() => handleSelect(p)}
            style={{
              flexShrink: 0, padding: '6px 12px', borderRadius: 8, border: 'none', cursor: 'pointer',
              background: selectedPlayer?.name === p.name ? `${archColor}25` : 'var(--bg-elevated)',
              color: selectedPlayer?.name === p.name ? archColor : 'var(--text-secondary)',
              borderLeft: selectedPlayer?.name === p.name ? `3px solid ${archColor}` : '3px solid transparent',
              fontSize: 11, fontFamily: '"IBM Plex Mono"', transition: 'all 0.15s'
            }}>
            #{p.shirt} {p.name.split(' ').pop()}
          </button>
        ))}
      </div>

      {/* Territory label */}
      {mode === 'heatmap' && heatmapData?.label && (
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}
          style={{ marginTop: 12, padding: '10px 14px', borderRadius: 8, background: 'var(--bg-elevated)', fontSize: 13, color: 'var(--text-secondary)' }}>
          📍 {heatmapData.label}
        </motion.div>
      )}
    </div>
  )
}
