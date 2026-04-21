import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts'
import { useFixtures, useArchetypeWinRates, useDrift } from '../hooks/index.js'
import { ArchetypeBadge, Skeleton } from '../components/UI.jsx'
import { searchTeams } from '../utils/api.js'

const STORIES = [
  { title: 'Liverpool pressed harder than any champion in a decade', sub: 'How Slot kept the Klopp DNA while adding tactical nuance', link: '/team/liverpool', emoji: '⚡', color: '#EF4444' },
  { title: 'Arsenal drew too many — the data shows why', sub: 'The Gunners dominated possession but lacked the clinical edge to convert', link: '/team/arsenal', emoji: '🔵', color: '#3B82F6' },
  { title: 'Salah: 29 goals, 18 assists — the greatest individual PL season?', sub: 'The numbers behind Mohamed Salah\'s record-equalling Golden Boot', link: '/team/liverpool', emoji: '🏆', color: '#F59E0B' },
]

function StoryCard({ story }) {
  return (
    <Link to={story.link}>
      <motion.div whileHover={{ y: -4, scale: 1.01 }} transition={{ duration: 0.2 }}
        style={{
          background: 'var(--bg-surface)', border: '1px solid var(--border-subtle)',
          borderRadius: 14, padding: 22, borderTop: `3px solid ${story.color}`,
          cursor: 'pointer', height: '100%'
        }}>
        <div style={{ fontSize: 28, marginBottom: 10 }}>{story.emoji}</div>
        <h3 style={{ fontFamily: '"Bebas Neue"', fontSize: 20, letterSpacing: 1, color: 'var(--text-primary)', marginBottom: 6, lineHeight: 1.2 }}>
          {story.title}
        </h3>
        <p style={{ fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.5 }}>{story.sub}</p>
        <p style={{ fontSize: 11, color: story.color, marginTop: 12, fontFamily: '"IBM Plex Mono"' }}>Read more →</p>
      </motion.div>
    </Link>
  )
}

function FixtureRow({ fixture }) {
  return (
    <Link to={`/clash/${fixture.home_slug}/${fixture.away_slug}`}>
      <motion.div whileHover={{ backgroundColor: 'var(--bg-elevated)' }}
        style={{ display: 'flex', alignItems: 'center', gap: 12, padding: '12px 16px', borderRadius: 10, transition: 'background 0.15s', cursor: 'pointer' }}>
        <div style={{ flex: 1, display: 'flex', alignItems: 'center', gap: 8 }}>
          <img src={`https://upload.wikimedia.org/wikipedia/en/thumb/`} style={{ width: 24, height: 24, objectFit: 'contain' }} alt="" onError={e => e.target.style.display='none'} />
          <span style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-primary)' }}>{fixture.home_name}</span>
          {fixture.home_archetype && <ArchetypeBadge archetypeId={fixture.home_archetype} />}
        </div>
        <span style={{ fontFamily: '"IBM Plex Mono"', color: 'var(--text-tertiary)', fontSize: 11 }}>VS</span>
        <div style={{ flex: 1, display: 'flex', alignItems: 'center', gap: 8, justifyContent: 'flex-end', flexDirection: 'row-reverse' }}>
          <span style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-primary)' }}>{fixture.away_name}</span>
          {fixture.away_archetype && <ArchetypeBadge archetypeId={fixture.away_archetype} />}
        </div>
        <span style={{ fontSize: 10, color: 'var(--interactive)', fontFamily: '"IBM Plex Mono"', flexShrink: 0 }}>Read Report →</span>
      </motion.div>
    </Link>
  )
}

function DriftCard({ alert }) {
  return (
    <Link to={`/team/${alert.team_slug}`}>
      <motion.div whileHover={{ y: -2 }}
        style={{ background: 'var(--bg-surface)', border: '1px solid var(--border-subtle)', borderRadius: 12, padding: 16, cursor: 'pointer' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 10 }}>
          <p style={{ fontWeight: 600, color: 'var(--text-primary)', fontSize: 14 }}>{alert.team_name}</p>
          <span style={{ fontSize: 10, color: '#F59E0B', background: '#F59E0B15', padding: '2px 8px', borderRadius: 20, fontFamily: '"IBM Plex Mono"' }}>⚠ SHIFTING</span>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 10 }}>
          <ArchetypeBadge archetypeId={alert.archetype_before} />
          <span style={{ color: 'var(--text-tertiary)', fontSize: 12 }}>→</span>
          <ArchetypeBadge archetypeId={alert.archetype_now} />
        </div>
        <p style={{ fontSize: 12, color: 'var(--text-secondary)' }}>{alert.probable_cause}</p>
      </motion.div>
    </Link>
  )
}

export default function Home() {
  const [q, setQ] = useState('')
  const [results, setResults] = useState([])
  const nav = useNavigate()
  const { data: fixtures, loading: fixturesLoading } = useFixtures()
  const { data: winRates, loading: wrLoading } = useArchetypeWinRates()
  const { data: driftAlerts, loading: driftLoading } = useDrift()

  const handleSearch = async (val) => {
    setQ(val)
    if (val.length > 1) {
      const r = await searchTeams(val)
      setResults(r)
    } else setResults([])
  }

  const goTeam = (slug) => { nav(`/team/${slug}`); setQ(''); setResults([]) }

  return (
    <div style={{ maxWidth: 1200, margin: '0 auto', padding: '0 20px 60px' }}>
      {/* Hero */}
      <section style={{ textAlign: 'center', padding: '72px 20px 56px' }}>
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.5 }}>
          <p style={{ fontFamily: '"IBM Plex Mono"', fontSize: 11, color: 'var(--interactive)', letterSpacing: '0.12em', marginBottom: 12 }}>
            2024/25 PREMIER LEAGUE · FINAL STANDINGS LOADED
          </p>
          <h1 style={{ fontFamily: '"Bebas Neue"', fontSize: 'clamp(48px, 8vw, 88px)', letterSpacing: 4, color: 'var(--text-primary)', lineHeight: 1, marginBottom: 16 }}>
            HOW DOES YOUR<br />
            <span style={{ background: 'linear-gradient(135deg, #3B82F6, #8B5CF6)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
              TEAM PLAY?
            </span>
          </h1>
          <p style={{ fontSize: 18, color: 'var(--text-secondary)', maxWidth: 520, margin: '0 auto 36px', lineHeight: 1.6 }}>
            Real tactical data. Plain English. No analyst required.
          </p>

          {/* Big search */}
          <div style={{ position: 'relative', maxWidth: 480, margin: '0 auto' }}>
            <input value={q} onChange={e => handleSearch(e.target.value)}
              placeholder="Search for any Premier League team…"
              style={{
                width: '100%', padding: '16px 20px', fontSize: 16, borderRadius: 14, outline: 'none',
                background: 'var(--bg-surface)', border: '1px solid var(--border-default)',
                color: 'var(--text-primary)', fontFamily: 'Sora'
              }} />
            {results.length > 0 && (
              <div style={{
                position: 'absolute', top: '100%', left: 0, right: 0, marginTop: 6, borderRadius: 12,
                background: 'var(--bg-overlay)', border: '1px solid var(--border-default)',
                boxShadow: '0 20px 40px rgba(0,0,0,0.5)', zIndex: 50
              }}>
                {results.map(r => (
                  <button key={r.id} onMouseDown={() => goTeam(r.slug)}
                    style={{ width: '100%', display: 'flex', alignItems: 'center', gap: 12, padding: '12px 16px', background: 'none', border: 'none', cursor: 'pointer', color: 'var(--text-primary)' }}>
                    <span style={{ fontSize: 14, fontWeight: 600 }}>{r.name}</span>
                    <ArchetypeBadge archetypeId={r.archetype} />
                  </button>
                ))}
              </div>
            )}
          </div>

          <p style={{ marginTop: 16, fontSize: 12, color: 'var(--text-tertiary)' }}>
            Or explore: <Link to="/archetypes" style={{ color: 'var(--interactive)' }}>Style Archetypes</Link>
            {' · '}<Link to="/league/premier-league/landscape" style={{ color: 'var(--interactive)' }}>League Landscape</Link>
            {' · '}<Link to="/drift" style={{ color: 'var(--interactive)' }}>Drift Feed</Link>
          </p>
        </motion.div>
      </section>

      {/* Featured Stories */}
      <section style={{ marginBottom: 56 }}>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: 16 }}>
          {STORIES.map((s, i) => (
            <motion.div key={i} initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.08 }}>
              <StoryCard story={s} />
            </motion.div>
          ))}
        </div>
      </section>

      {/* Three columns */}
      <section style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: 24 }}>
        {/* Drift alerts */}
        <div>
          <h2 style={{ fontFamily: '"Bebas Neue"', fontSize: 22, letterSpacing: 2, color: 'var(--text-primary)', marginBottom: 14 }}>
            ⚡ Style Shifts This Week
          </h2>
          {driftLoading ? [1,2].map(i => <Skeleton key={i} h={100} style={{ marginBottom: 10 }} />) :
            (driftAlerts || []).slice(0, 3).map((a, i) => <div key={i} style={{ marginBottom: 10 }}><DriftCard alert={a} /></div>)}
          {(!driftLoading && !driftAlerts?.length) && (
            <p style={{ color: 'var(--text-tertiary)', fontSize: 13 }}>No major style shifts detected this week.</p>
          )}
        </div>

        {/* Upcoming fixtures */}
        <div>
          <h2 style={{ fontFamily: '"Bebas Neue"', fontSize: 22, letterSpacing: 2, color: 'var(--text-primary)', marginBottom: 14 }}>
            🗓️ Weekend Clashes
          </h2>
          <div style={{ background: 'var(--bg-surface)', border: '1px solid var(--border-subtle)', borderRadius: 12, overflow: 'hidden' }}>
            {fixturesLoading ? [1,2,3].map(i => <Skeleton key={i} h={52} style={{ margin: 8 }} />) :
              (fixtures || []).slice(0, 5).map((f, i) => <FixtureRow key={i} fixture={f} />)}
          </div>
        </div>

        {/* Win rates by archetype */}
        <div>
          <h2 style={{ fontFamily: '"Bebas Neue"', fontSize: 22, letterSpacing: 2, color: 'var(--text-primary)', marginBottom: 14 }}>
            🏆 Which Style Is Winning?
          </h2>
          <div style={{ background: 'var(--bg-surface)', border: '1px solid var(--border-subtle)', borderRadius: 12, padding: 16 }}>
            {wrLoading ? <Skeleton h={200} /> : (
              <ResponsiveContainer width="100%" height={200}>
                <BarChart data={winRates || []} layout="vertical" margin={{ left: -10 }}>
                  <XAxis type="number" domain={[0, 100]} tick={{ fill: 'var(--text-tertiary)', fontSize: 9 }} />
                  <YAxis type="category" dataKey="label" tick={{ fill: 'var(--text-secondary)', fontSize: 10 }} width={110} />
                  <Tooltip formatter={(v) => [`${v}%`, 'Win Rate']}
                    contentStyle={{ background: 'var(--bg-overlay)', border: '1px solid var(--border-default)', borderRadius: 8, fontSize: 12 }} />
                  <Bar dataKey="win_pct" radius={[0, 4, 4, 0]}>
                    {(winRates || []).map((e, i) => <Cell key={i} fill={e.color} />)}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            )}
          </div>
        </div>
      </section>
    </div>
  )
}
