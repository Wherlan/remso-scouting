import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { useDrift } from '../hooks/index.js'
import { ArchetypeBadge, Skeleton, SectionHeading } from '../components/UI.jsx'
import LeagueLandscape from '../components/LeagueLandscape.jsx'

export function DriftFeed() {
  const { data: alerts, loading } = useDrift()

  return (
    <div style={{ maxWidth: 900, margin: '0 auto', padding: '36px 20px 60px' }}>
      <div style={{ marginBottom: 36 }}>
        <h1 style={{ fontFamily: '"Bebas Neue"', fontSize: 'clamp(36px, 6vw, 56px)', letterSpacing: 4, color: 'var(--text-primary)', marginBottom: 8 }}>
          DRIFT FEED
        </h1>
        <p style={{ fontSize: 16, color: 'var(--text-secondary)' }}>
          Teams that have changed how they play this season — the data spotted it before the pundits did.
        </p>
      </div>

      {loading ? (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
          {[1,2,3,4].map(i => <Skeleton key={i} h={130} />)}
        </div>
      ) : !alerts?.length ? (
        <div style={{ textAlign: 'center', padding: '60px 20px', color: 'var(--text-tertiary)' }}>
          <p style={{ fontSize: 40, marginBottom: 12 }}>📊</p>
          <p style={{ fontSize: 16 }}>No significant style shifts detected right now.</p>
          <p style={{ fontSize: 13, marginTop: 8 }}>Check back after the next round of fixtures.</p>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
          {alerts.map((alert, i) => (
            <motion.div key={i} initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }}
              transition={{ delay: i * 0.06 }}>
              <Link to={`/team/${alert.team_slug}`} style={{ textDecoration: 'none' }}>
                <motion.div whileHover={{ y: -2 }} style={{
                  background: 'var(--bg-surface)', border: '1px solid var(--border-subtle)',
                  borderLeft: '4px solid #F59E0B', borderRadius: 14, padding: '18px 22px',
                  display: 'grid', gridTemplateColumns: '1fr auto', gap: 20, alignItems: 'center'
                }}>
                  <div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 10 }}>
                      <p style={{ fontFamily: '"Bebas Neue"', fontSize: 22, letterSpacing: 2, color: 'var(--text-primary)' }}>
                        {alert.team_name}
                      </p>
                      <span style={{ fontSize: 10, color: '#F59E0B', background: '#F59E0B15', padding: '2px 8px', borderRadius: 20, fontFamily: '"IBM Plex Mono"' }}>
                        ⚠ SHIFTING
                      </span>
                    </div>

                    <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 12 }}>
                      <ArchetypeBadge archetypeId={alert.archetype_before} />
                      <span style={{ fontSize: 18, color: 'var(--text-tertiary)' }}>→</span>
                      <ArchetypeBadge archetypeId={alert.archetype_now} />
                    </div>

                    <div style={{ display: 'flex', gap: 16, flexWrap: 'wrap', marginBottom: 10 }}>
                      {(alert.axes_changed || []).map(change => (
                        <div key={change.axis} style={{ fontFamily: '"IBM Plex Mono"', fontSize: 11 }}>
                          <span style={{ color: 'var(--text-tertiary)' }}>{change.label}: </span>
                          <span style={{ color: change.delta > 0 ? '#22C55E' : '#EF4444', fontWeight: 700 }}>
                            {change.direction}{Math.abs(Math.round(change.delta))} pts
                          </span>
                        </div>
                      ))}
                    </div>

                    <p style={{ fontSize: 12, color: 'var(--text-tertiary)', fontStyle: 'italic' }}>
                      💡 {alert.probable_cause}
                    </p>
                  </div>

                  <div style={{ textAlign: 'right', flexShrink: 0 }}>
                    <p style={{ fontSize: 10, color: 'var(--interactive)', fontFamily: '"IBM Plex Mono"' }}>View Profile →</p>
                  </div>
                </motion.div>
              </Link>
            </motion.div>
          ))}
        </div>
      )}
    </div>
  )
}

export default function LeagueLandscapePage() {
  return (
    <div style={{ maxWidth: 1200, margin: '0 auto', padding: '36px 20px 60px' }}>
      <div style={{ marginBottom: 32 }}>
        <h1 style={{ fontFamily: '"Bebas Neue"', fontSize: 'clamp(36px, 6vw, 56px)', letterSpacing: 4, color: 'var(--text-primary)', marginBottom: 8 }}>
          LEAGUE STYLE LANDSCAPE
        </h1>
        <p style={{ fontSize: 15, color: 'var(--text-secondary)', maxWidth: 620 }}>
          See the whole Premier League at once. Teams that cluster together play similarly. Teams far apart play nothing alike. Click any dot to visit that team's profile.
        </p>
      </div>
      <LeagueLandscape league="premier-league" />
    </div>
  )
}
