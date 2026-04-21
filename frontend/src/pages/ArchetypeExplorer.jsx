import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { useArchetypes } from '../hooks/index.js'
import TacticalRadar from '../components/TacticalRadar.jsx'
import { Skeleton } from '../components/UI.jsx'
import { ARCHETYPES, DNA_AXES } from '../utils/archetypeConfig.js'

const DNA_BY_ARCHETYPE = {
  GEGENPRESSER: { press_intensity: 82, press_height: 78, possession_dominance: 44, directness: 38, width_of_attack: 55, transition_speed: 76, defensive_line_height: 68, set_piece_reliance: 30 },
  POSSESSION_CONTROLLER: { press_intensity: 65, press_height: 72, possession_dominance: 68, directness: 28, width_of_attack: 48, transition_speed: 52, defensive_line_height: 72, set_piece_reliance: 28 },
  DIRECT_COUNTER: { press_intensity: 38, press_height: 35, possession_dominance: 34, directness: 74, width_of_attack: 52, transition_speed: 78, defensive_line_height: 32, set_piece_reliance: 42 },
  LOW_BLOCK_DEFENSIVE: { press_intensity: 30, press_height: 28, possession_dominance: 36, directness: 62, width_of_attack: 45, transition_speed: 48, defensive_line_height: 25, set_piece_reliance: 68 },
  WIDE_AND_DIRECT: { press_intensity: 52, press_height: 48, possession_dominance: 38, directness: 68, width_of_attack: 82, transition_speed: 58, defensive_line_height: 45, set_piece_reliance: 62 },
  HYBRID_ADAPTIVE: { press_intensity: 55, press_height: 55, possession_dominance: 55, directness: 55, width_of_attack: 55, transition_speed: 55, defensive_line_height: 55, set_piece_reliance: 45 },
}

export function ArchetypeExplorer() {
  const { data: archetypes, loading } = useArchetypes()

  return (
    <div style={{ maxWidth: 1200, margin: '0 auto', padding: '36px 20px 60px' }}>
      <div style={{ textAlign: 'center', marginBottom: 48 }}>
        <h1 style={{ fontFamily: '"Bebas Neue"', fontSize: 'clamp(36px, 6vw, 64px)', letterSpacing: 4, color: 'var(--text-primary)', marginBottom: 12 }}>
          EVERY TEAM PLAYS DIFFERENTLY
        </h1>
        <p style={{ fontSize: 16, color: 'var(--text-secondary)', maxWidth: 560, margin: '0 auto' }}>
          Which style is yours? Six archetypes — six different answers to the same question: how do you win football matches?
        </p>
      </div>

      {loading ? (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))', gap: 20 }}>
          {[1,2,3,4,5,6].map(i => <Skeleton key={i} h={420} />)}
        </div>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))', gap: 20 }}>
          {(archetypes || Object.values(ARCHETYPES)).map((arch, i) => {
            const config = ARCHETYPES[arch.id] || arch
            const dna = DNA_BY_ARCHETYPE[arch.id] || {}
            const teams = arch.teams || []
            const winPct = arch.wins && (arch.wins + arch.draws + arch.losses)
              ? Math.round(arch.wins / (arch.wins + arch.draws + arch.losses) * 100) : null

            return (
              <motion.div key={arch.id} initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.07 }} whileHover={{ y: -4 }}
                style={{
                  background: 'var(--bg-surface)', borderRadius: 16,
                  border: `1px solid ${config.color}30`, borderTop: `3px solid ${config.color}`,
                  padding: 24, cursor: 'default'
                }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 16 }}>
                  <div>
                    <span style={{ fontSize: 32 }}>{config.icon}</span>
                    <h2 style={{ fontFamily: '"Bebas Neue"', fontSize: 28, letterSpacing: 2, color: config.color, lineHeight: 1, marginTop: 6 }}>
                      {config.label}
                    </h2>
                    <p style={{ fontSize: 13, color: 'var(--text-secondary)', marginTop: 4, fontStyle: 'italic' }}>{config.tagline}</p>
                  </div>
                  <TacticalRadar dna={dna} archetypeId={arch.id} size={90} />
                </div>

                <p style={{ fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.6, marginBottom: 16 }}>
                  {config.fan_description}
                </p>

                {/* Example teams */}
                <div style={{ marginBottom: 14 }}>
                  <p style={{ fontSize: 10, color: 'var(--text-tertiary)', fontFamily: '"IBM Plex Mono"', letterSpacing: '0.08em', marginBottom: 6 }}>EXAMPLES</p>
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                    {(config.examples || []).map(e => (
                      <span key={e} style={{ fontSize: 11, padding: '3px 9px', borderRadius: 20, background: `${config.color}15`, color: config.color, fontFamily: '"IBM Plex Mono"' }}>
                        {e}
                      </span>
                    ))}
                  </div>
                </div>

                {/* Stats */}
                {winPct !== null && (
                  <div style={{ display: 'flex', gap: 16, padding: '10px 0', borderTop: '1px solid var(--border-subtle)', fontSize: 12, fontFamily: '"IBM Plex Mono"' }}>
                    <div><p style={{ color: 'var(--text-tertiary)', fontSize: 9 }}>WIN%</p><p style={{ color: config.color, fontWeight: 700 }}>{winPct}%</p></div>
                    <div><p style={{ color: 'var(--text-tertiary)', fontSize: 9 }}>W</p><p style={{ color: '#22C55E' }}>{arch.wins}</p></div>
                    <div><p style={{ color: 'var(--text-tertiary)', fontSize: 9 }}>D</p><p style={{ color: '#F59E0B' }}>{arch.draws}</p></div>
                    <div><p style={{ color: 'var(--text-tertiary)', fontSize: 9 }}>L</p><p style={{ color: '#EF4444' }}>{arch.losses}</p></div>
                  </div>
                )}

                {/* Teams in this archetype */}
                {teams.length > 0 && (
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6, marginTop: 12 }}>
                    {teams.slice(0, 6).map(t => (
                      <Link key={t.id} to={`/team/${t.slug}`}
                        style={{ fontSize: 11, color: 'var(--text-secondary)', textDecoration: 'none', padding: '2px 8px', borderRadius: 4, background: 'var(--bg-elevated)' }}>
                        {t.name}
                      </Link>
                    ))}
                  </div>
                )}
              </motion.div>
            )
          })}
        </div>
      )}
    </div>
  )
}

export default ArchetypeExplorer
