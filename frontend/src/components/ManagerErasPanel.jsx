import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import TacticalRadar from './TacticalRadar.jsx'
import { getArchetype } from '../utils/archetypeConfig.js'
import { Skeleton, ArchetypeBadge } from './UI.jsx'

const AXIS_LABELS = {
  press_intensity: 'Pressing', press_height: 'Press Height', possession_dominance: 'Possession',
  directness: 'Directness', width_of_attack: 'Width', transition_speed: 'Transitions',
  defensive_line_height: 'Defensive Line', set_piece_reliance: 'Set Pieces'
}

function EraCard({ era, isFirst }) {
  const [expanded, setExpanded] = useState(false)
  const [comparing, setComparing] = useState(false)
  const arch = getArchetype(era.archetype)
  const delta = era.delta_vs_previous
  const topChanges = delta?.top_changes || []
  const endLabel = era.end_date ? era.end_date.slice(0, 7) : 'present'
  const startLabel = era.start_date.slice(0, 7)

  return (
    <motion.div layout
      style={{
        minWidth: 200, maxWidth: expanded ? 320 : 200, borderRadius: 12,
        background: 'var(--bg-surface)', border: '1px solid var(--border-subtle)',
        borderLeft: `3px solid ${arch.color}`, padding: 16,
        cursor: 'pointer', flexShrink: 0, transition: 'max-width 0.3s ease'
      }}
      onClick={() => setExpanded(e => !e)}
      whileHover={{ y: -2 }}>
      {/* Header */}
      <div style={{ marginBottom: 10 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 4 }}>
          <span style={{ fontSize: 20 }}>{era.nationality}</span>
          <p style={{ fontFamily: '"Bebas Neue"', fontSize: 20, color: 'var(--text-primary)', lineHeight: 1 }}>
            {era.manager_name}
          </p>
        </div>
        <p style={{ fontSize: 10, color: 'var(--text-tertiary)', fontFamily: '"IBM Plex Mono"' }}>
          {startLabel} – {endLabel} ({era.games_managed} games)
        </p>
      </div>

      <ArchetypeBadge archetypeId={era.archetype} />

      {/* Mini radar */}
      <div style={{ margin: '12px 0', display: 'flex', justifyContent: 'center' }}>
        <TacticalRadar dna={era.era_dna} archetypeId={era.archetype} size={100} />
      </div>

      {/* Stats row */}
      <div style={{ display: 'flex', gap: 12, fontSize: 12, fontFamily: '"IBM Plex Mono"' }}>
        <div>
          <p style={{ color: 'var(--text-tertiary)', fontSize: 9 }}>WIN%</p>
          <p style={{ color: arch.color, fontWeight: 700 }}>{Math.round((era.win_rate || 0) * 100)}%</p>
        </div>
        <div>
          <p style={{ color: 'var(--text-tertiary)', fontSize: 9 }}>GF/G</p>
          <p style={{ color: 'var(--text-primary)' }}>{era.goals_per_game?.toFixed(1)}</p>
        </div>
        <div>
          <p style={{ color: 'var(--text-tertiary)', fontSize: 9 }}>GA/G</p>
          <p style={{ color: 'var(--text-secondary)' }}>{era.goals_conceded_per_game?.toFixed(1)}</p>
        </div>
      </div>

      {/* Expanded: delta vs previous */}
      <AnimatePresence>
        {expanded && !isFirst && (
          <motion.div initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }} style={{ overflow: 'hidden' }}>
            <div style={{ borderTop: '1px solid var(--border-subtle)', marginTop: 12, paddingTop: 12 }}>
              <p style={{ fontSize: 10, color: 'var(--text-tertiary)', marginBottom: 8, fontFamily: '"IBM Plex Mono"' }}>
                WHAT CHANGED WHEN THEY ARRIVED
              </p>
              {topChanges.slice(0, 3).map(([axis, delta_val]) => {
                const d = typeof delta_val === 'number' ? delta_val : 0
                const isUp = d > 0
                return (
                  <div key={axis} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 6 }}>
                    <span style={{ fontSize: 11, color: 'var(--text-secondary)' }}>{AXIS_LABELS[axis] || axis}</span>
                    <span style={{ fontSize: 11, fontFamily: '"IBM Plex Mono"', color: isUp ? '#22C55E' : '#EF4444', fontWeight: 700 }}>
                      {isUp ? '↑' : '↓'} {Math.abs(Math.round(d))} pts
                    </span>
                  </div>
                )
              })}
            </div>
          </motion.div>
        )}
        {expanded && isFirst && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}
            style={{ borderTop: '1px solid var(--border-subtle)', marginTop: 12, paddingTop: 10 }}>
            <p style={{ fontSize: 11, color: 'var(--text-tertiary)', fontStyle: 'italic' }}>
              No previous era to compare
            </p>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  )
}

export default function ManagerErasPanel({ eras = [], loading }) {
  if (loading) return (
    <div style={{ display: 'flex', gap: 12 }}>
      {[1,2,3].map(i => <Skeleton key={i} h={260} w={200} />)}
    </div>
  )
  if (!eras.length) return null

  return (
    <div>
      <p style={{ fontSize: 12, color: 'var(--text-tertiary)', marginBottom: 14, fontStyle: 'italic' }}>
        Click any card to see what changed when that manager arrived
      </p>
      <div className="scrollbar-hide" style={{ display: 'flex', gap: 12, overflowX: 'auto', paddingBottom: 8 }}>
        {eras.map((era, i) => (
          <EraCard key={era.id || i} era={era} isFirst={i === 0} />
        ))}
      </div>
    </div>
  )
}
