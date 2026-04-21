import { useParams } from 'react-router-dom'
import { motion } from 'framer-motion'
import { useClash } from '../hooks/index.js'
import TacticalRadar from '../components/TacticalRadar.jsx'
import { ArchetypeBadge, StatBox, ClashRatingBar, Skeleton, SectionHeading, Card } from '../components/UI.jsx'

function TeamCard({ team }) {
  if (!team) return null
  return (
    <div style={{ background: 'var(--bg-surface)', border: '1px solid var(--border-subtle)', borderRadius: 14, padding: 20, textAlign: 'center' }}>
      {team.badge_url && (
        <img src={team.badge_url} style={{ width: 56, height: 56, objectFit: 'contain', margin: '0 auto 10px' }}
          alt={team.name} onError={e => e.target.style.display='none'} />
      )}
      <h2 style={{ fontFamily: '"Bebas Neue"', fontSize: 26, letterSpacing: 2, color: 'var(--text-primary)', marginBottom: 8 }}>{team.name}</h2>
      <ArchetypeBadge archetypeId={team.archetype} size="lg" />
      {team.auto_summary && <p style={{ fontSize: 12, color: 'var(--text-secondary)', marginTop: 10, lineHeight: 1.5 }}>{team.auto_summary}</p>}
    </div>
  )
}

function HistoricalCard({ match }) {
  const aWon = match.score_a > match.score_b
  const bWon = match.score_b > match.score_a
  return (
    <div style={{ background: 'var(--bg-elevated)', borderRadius: 10, padding: '12px 16px', display: 'flex', alignItems: 'center', gap: 12 }}>
      <div style={{ flex: 1, textAlign: 'right' }}>
        <p style={{ fontSize: 13, fontWeight: aWon ? 700 : 400, color: aWon ? 'var(--text-primary)' : 'var(--text-secondary)' }}>{match.team_a}</p>
      </div>
      <div style={{ textAlign: 'center', flexShrink: 0 }}>
        <p style={{ fontFamily: '"Bebas Neue"', fontSize: 22, letterSpacing: 2, color: 'var(--text-primary)' }}>
          {match.score_a} – {match.score_b}
        </p>
        <p style={{ fontSize: 9, color: 'var(--text-tertiary)', fontFamily: '"IBM Plex Mono"' }}>{match.date?.slice(0, 7)}</p>
      </div>
      <div style={{ flex: 1 }}>
        <p style={{ fontSize: 13, fontWeight: bWon ? 700 : 400, color: bWon ? 'var(--text-primary)' : 'var(--text-secondary)' }}>{match.team_b}</p>
        <p style={{ fontSize: 10, color: 'var(--text-tertiary)' }}>{match.competition}</p>
      </div>
    </div>
  )
}

export default function ClashReport() {
  const { teamA, teamB } = useParams()
  const { data, loading } = useClash(teamA, teamB)

  if (loading) return (
    <div style={{ maxWidth: 1100, margin: '0 auto', padding: '40px 20px' }}>
      <div style={{ display: 'grid', gridTemplateColumns: '1fr auto 1fr', gap: 20, marginBottom: 24 }}>
        <Skeleton h={200} /><Skeleton h={200} w={60} /><Skeleton h={200} />
      </div>
      <Skeleton h={120} style={{ marginBottom: 16 }} />
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr 1fr', gap: 12 }}>
        {[1,2,3,4].map(i => <Skeleton key={i} h={100} />)}
      </div>
    </div>
  )

  if (!data) return <div style={{ padding: 80, textAlign: 'center', color: 'var(--text-secondary)' }}>Clash data not available</div>

  const { team_a, team_b, stats, historical_matches, story_bullets, drift_warning } = data
  const clashRating = stats?.style_clash_rating || 5

  return (
    <div style={{ maxWidth: 1100, margin: '0 auto', padding: '24px 20px 60px' }}>
      {/* Header */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr auto 1fr', gap: 20, alignItems: 'center', marginBottom: 28 }}>
        <TeamCard team={team_a} />
        <div style={{ textAlign: 'center', padding: '0 8px' }}>
          <p style={{ fontFamily: '"Bebas Neue"', fontSize: 36, color: 'var(--text-tertiary)', lineHeight: 1 }}>VS</p>
        </div>
        <TeamCard team={team_b} />
      </div>

      {/* Clash rating */}
      <Card style={{ marginBottom: 24 }}>
        <ClashRatingBar rating={clashRating} />
      </Card>

      {/* Drift warning */}
      {drift_warning && (
        <motion.div initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }}
          style={{ background: '#F59E0B12', border: '1px solid #F59E0B40', borderRadius: 12, padding: '14px 18px', marginBottom: 24, color: '#F59E0B', fontSize: 13, lineHeight: 1.5 }}>
          {drift_warning}
        </motion.div>
      )}

      {/* Story bullets */}
      <Card style={{ marginBottom: 24 }}>
        <SectionHeading title="The Story" sub="What the data says about this matchup" />
        <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
          {(story_bullets || []).map((b, i) => (
            <motion.div key={i} initial={{ opacity: 0, x: -12 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: i * 0.1 }}
              style={{ background: 'var(--bg-elevated)', borderRadius: 10, padding: '12px 16px', fontSize: 14, color: 'var(--text-secondary)', lineHeight: 1.6, borderLeft: '3px solid var(--interactive)' }}>
              {b}
            </motion.div>
          ))}
        </div>
      </Card>

      {/* Stats grid */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 12, marginBottom: 28 }}>
        <StatBox label="Style that tends to win" value={`${Math.round((stats?.win_rate_a || 0) * 100)}%`}
          caption={`${team_a?.archetype_label} sides win this fixture`} color={team_a?.archetype_color} />
        <StatBox label="Goals per game" value={stats?.goals_per_game?.toFixed(1)}
          caption={`Over 2.5 goals: ${Math.round((stats?.over_2_5_pct || 0) * 100)}% of the time`} />
        <StatBox label="Both teams score" value={`${Math.round((stats?.btts_pct || 0) * 100)}%`}
          caption="of these historical matchups" />
        <StatBox label="First goal before HT" value={`${Math.round((stats?.first_goal_before_ht_pct || 0) * 100)}%`}
          caption={`Sample: ${stats?.total_sample || 0} historical clashes`} />
      </div>

      {/* Radar comparison */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20, marginBottom: 28 }}>
        {[
          { team: team_a, label: 'A' },
          { team: team_b, label: 'B' },
        ].map(({ team }) => team && (
          <Card key={team.id}>
            <p style={{ fontFamily: '"Bebas Neue"', fontSize: 18, letterSpacing: 2, color: 'var(--text-primary)', marginBottom: 12 }}>{team.name} — Tactical DNA</p>
            <div style={{ display: 'flex', justifyContent: 'center' }}>
              <TacticalRadar dna={team.dna} archetypeId={team.archetype} size={220} />
            </div>
          </Card>
        ))}
      </div>

      {/* Historical matches */}
      {historical_matches?.length > 0 && (
        <Card>
          <SectionHeading title="Times This Has Happened Before" sub={`${stats?.total_sample || 0} similar archetype clashes in history`} />
          <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
            {historical_matches.slice(0, 5).map((m, i) => <HistoricalCard key={i} match={m} />)}
          </div>
        </Card>
      )}
    </div>
  )
}
