import { useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { useTeam, useTimeline, useManagers, usePositions } from '../hooks/index.js'
import TacticalRadar from '../components/TacticalRadar.jsx'
import StyleTimeline from '../components/StyleTimeline.jsx'
import ManagerErasPanel from '../components/ManagerErasPanel.jsx'
import ShotMap from '../components/ShotMap.jsx'
import PlayerHeatmap from '../components/PlayerHeatmap.jsx'
import { ArchetypeBadge, DriftPill, Skeleton, SectionHeading, Card } from '../components/UI.jsx'

const TABS = ['Tactical DNA', 'Shot Map', 'Player Heatmap', 'Manager Eras']

export default function TeamProfile() {
  const { slug } = useParams()
  const { data: team, loading: tl } = useTeam(slug)
  const { data: timeline, loading: ttl } = useTimeline(slug)
  const { data: managers, loading: ml } = useManagers(slug)
  const { data: positions } = usePositions('14566764', slug)
  const [tab, setTab] = useState('Tactical DNA')

  if (tl) return (
    <div style={{ maxWidth: 1200, margin: '0 auto', padding: '40px 20px' }}>
      <Skeleton h={200} style={{ marginBottom: 24, borderRadius: 16 }} />
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20 }}>
        <Skeleton h={320} /><Skeleton h={320} />
      </div>
    </div>
  )

  if (!team) return <div style={{ padding: 80, textAlign: 'center', color: 'var(--text-secondary)' }}>Team not found</div>

  const arch = { color: team.archetype_color || '#888', icon: team.archetype_icon || '', label: team.archetype_label || '' }
  const dna = team.dna || {}
  const vectors = timeline?.vectors || []
  const managerEras = timeline?.manager_eras || managers || []

  // Compute season avg DNA from first 15 gameweeks for comparison
  const seasonAvgDna = vectors.length > 5 ? (() => {
    const subset = vectors.slice(0, Math.floor(vectors.length * 0.6))
    const avg = {}
    Object.keys(dna).forEach(k => { avg[k] = subset.reduce((s, v) => s + (v[k] || 50), 0) / subset.length })
    return avg
  })() : null

  return (
    <div style={{ maxWidth: 1200, margin: '0 auto', padding: '0 20px 60px' }}>
      {/* Hero Banner */}
      <div style={{
        background: `linear-gradient(135deg, ${arch.color}12 0%, var(--bg-surface) 60%)`,
        border: '1px solid var(--border-subtle)', borderRadius: 20, padding: '32px 36px',
        margin: '24px 0', position: 'relative', overflow: 'hidden'
      }}>
        {/* Background glow */}
        <div style={{ position: 'absolute', top: -40, right: -40, width: 200, height: 200,
          background: arch.color, borderRadius: '50%', opacity: 0.04, pointerEvents: 'none' }} />

        <div style={{ display: 'flex', alignItems: 'flex-start', gap: 24, flexWrap: 'wrap' }}>
          {team.badge_url && (
            <img src={team.badge_url} style={{ width: 72, height: 72, objectFit: 'contain' }}
              alt={team.name} onError={e => e.target.style.display = 'none'} />
          )}
          <div style={{ flex: 1 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 12, flexWrap: 'wrap', marginBottom: 10 }}>
              <h1 style={{ fontFamily: '"Bebas Neue"', fontSize: 'clamp(32px, 5vw, 52px)', letterSpacing: 3, color: 'var(--text-primary)', lineHeight: 1 }}>
                {team.name}
              </h1>
              <ArchetypeBadge archetypeId={team.archetype} size="lg" />
              <DriftPill status={team.drift_status} />
            </div>
            <p style={{ fontSize: 13, color: 'var(--text-secondary)', marginBottom: 8 }}>
              {team.league} {team.league_position && `· ${team.league_position === 1 ? '🏆' : `#${team.league_position}`} in table`}
            </p>
            {team.auto_summary && (
              <p style={{ fontSize: 15, color: 'var(--text-primary)', lineHeight: 1.6, maxWidth: 600, fontWeight: 500 }}>
                "{team.auto_summary}"
              </p>
            )}
            {team.archetype_tagline && (
              <p style={{ fontSize: 13, color: arch.color, marginTop: 8, fontFamily: '"IBM Plex Mono"' }}>
                {arch.icon} {team.archetype_tagline}
              </p>
            )}
          </div>
        </div>
      </div>

      {/* Tabs */}
      <div style={{ display: 'flex', gap: 4, marginBottom: 28, borderBottom: '1px solid var(--border-subtle)', paddingBottom: 0 }}>
        {TABS.map(t => (
          <button key={t} onClick={() => setTab(t)}
            style={{
              padding: '10px 18px', background: 'none', border: 'none', cursor: 'pointer', fontSize: 13,
              color: tab === t ? 'var(--text-primary)' : 'var(--text-tertiary)',
              borderBottom: tab === t ? `2px solid ${arch.color}` : '2px solid transparent',
              fontWeight: tab === t ? 600 : 400, marginBottom: -1, transition: 'all 0.15s'
            }}>
            {t}
          </button>
        ))}
      </div>

      {/* Tab content */}
      {tab === 'Tactical DNA' && (
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: 24, marginBottom: 28 }}>
            {/* Radar */}
            <Card>
              <SectionHeading title="Tactical Fingerprint" sub="How they play vs their season average" />
              <div style={{ display: 'flex', justifyContent: 'center', marginBottom: 16 }}>
                <TacticalRadar dna={dna} seasonAvg={seasonAvgDna} archetypeId={team.archetype} size={280} />
              </div>
              <div style={{ background: `${arch.color}10`, borderRadius: 10, padding: '12px 16px', border: `1px solid ${arch.color}25` }}>
                <p style={{ fontWeight: 600, color: arch.color, marginBottom: 4 }}>{arch.icon} {arch.label}</p>
                <p style={{ fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.5 }}>
                  {team.archetype_tagline}
                </p>
              </div>
            </Card>

            {/* Style twins */}
            <Card>
              <SectionHeading title="Teams That Play Like This" sub="Cosine similarity across all 8 tactical axes" />
              {(team.style_twins || []).map((twin, i) => (
                <Link key={i} to={`/team/${twin.slug}`}>
                  <motion.div whileHover={{ x: 4 }}
                    style={{ display: 'flex', alignItems: 'center', gap: 12, padding: '10px 0',
                      borderBottom: i < 3 ? '1px solid var(--border-subtle)' : 'none' }}>
                    {twin.badge_url && <img src={twin.badge_url} style={{ width: 28, height: 28, objectFit: 'contain' }} alt="" onError={e => e.target.style.display='none'} />}
                    <div style={{ flex: 1 }}>
                      <p style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-primary)' }}>{twin.name}</p>
                      <p style={{ fontSize: 11, color: 'var(--text-tertiary)' }}>{twin.league}</p>
                    </div>
                    <div style={{ textAlign: 'right' }}>
                      <ArchetypeBadge archetypeId={twin.archetype} />
                      <p style={{ fontSize: 10, color: 'var(--text-tertiary)', marginTop: 3, fontFamily: '"IBM Plex Mono"' }}>
                        {Math.round((twin.similarity || 0) * 100)}% similar
                      </p>
                    </div>
                  </motion.div>
                </Link>
              ))}
              {!team.style_twins?.length && (
                <p style={{ color: 'var(--text-tertiary)', fontSize: 13 }}>Add more teams to find style twins.</p>
              )}
            </Card>
          </div>

          {/* Style timeline */}
          <Card style={{ marginBottom: 24 }}>
            <SectionHeading title="Style Over Time" sub="Select up to 3 axes to compare across the season" />
            <StyleTimeline vectors={vectors} managerEras={managerEras} loading={ttl} />
          </Card>

          {/* Upcoming fixtures */}
          <Card>
            <SectionHeading title="Upcoming Fixtures" sub="Click to read the tactical clash report" />
            <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
              {[
                { name: 'Liverpool', slug: 'liverpool', archetype: 'GEGENPRESSER' },
                { name: 'Man City', slug: 'man-city', archetype: 'POSSESSION_CONTROLLER' },
                { name: 'Chelsea', slug: 'chelsea', archetype: 'HYBRID_ADAPTIVE' },
              ].filter(f => f.slug !== slug).map((opp, i) => (
                <Link key={i} to={`/clash/${slug}/${opp.slug}`}>
                  <motion.div whileHover={{ y: -2 }}
                    style={{ background: 'var(--bg-elevated)', borderRadius: 10, padding: '12px 16px', minWidth: 140 }}>
                    <p style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 6 }}>vs {opp.name}</p>
                    <ArchetypeBadge archetypeId={opp.archetype} />
                    <p style={{ fontSize: 10, color: 'var(--interactive)', marginTop: 8, fontFamily: '"IBM Plex Mono"' }}>Clash Report →</p>
                  </motion.div>
                </Link>
              ))}
            </div>
          </Card>
        </motion.div>
      )}

      {tab === 'Shot Map' && (
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
          <Card>
            <SectionHeading title="Shot Map" sub="Every shot this season — circle size = xG quality" />
            <ShotMap teamId={slug} />
          </Card>
        </motion.div>
      )}

      {tab === 'Player Heatmap' && (
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
          <Card>
            <SectionHeading title="Formation & Heatmaps" sub="Click a player to see their territory on the pitch" />
            <PlayerHeatmap teamData={positions || { players: [], selected_player_heatmap: null }} archColor={arch.color} />
          </Card>
        </motion.div>
      )}

      {tab === 'Manager Eras' && (
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
          <Card>
            <SectionHeading title="How Each Manager Changed the Team" sub="Hover any card — expand to see the exact shifts in data" />
            <ManagerErasPanel eras={managers || []} loading={ml} />
          </Card>
        </motion.div>
      )}
    </div>
  )
}
