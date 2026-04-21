import { useState, useRef, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { searchTeams } from '../utils/api.js'
import { getArchetype } from '../utils/archetypeConfig.js'

export default function Navbar() {
  const [q, setQ] = useState('')
  const [results, setResults] = useState([])
  const [open, setOpen] = useState(false)
  const [loading, setLoading] = useState(false)
  const nav = useNavigate()
  const timer = useRef(null)

  useEffect(() => {
    clearTimeout(timer.current)
    if (!q.trim()) { setResults([]); setOpen(false); return }
    setLoading(true)
    timer.current = setTimeout(() => {
      searchTeams(q).then(r => { setResults(r); setOpen(true); setLoading(false) }).catch(() => setLoading(false))
    }, 300)
  }, [q])

  const go = (slug) => { nav(`/team/${slug}`); setQ(''); setOpen(false) }

  return (
    <nav style={{ background: 'var(--bg-surface)', borderBottom: '1px solid var(--border-subtle)' }}
      className="sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 h-14 flex items-center gap-6">
        {/* Logo */}
        <Link to="/" className="flex items-center gap-2 flex-shrink-0">
          <div className="w-7 h-7 rounded-lg flex items-center justify-center text-xs font-bold"
            style={{ background: 'linear-gradient(135deg, #3B82F6, #8B5CF6)' }}>R</div>
          <span className="font-bebas text-xl tracking-widest" style={{ color: 'var(--text-primary)' }}>REMSO</span>
        </Link>

        {/* Search */}
        <div className="flex-1 max-w-md relative">
          <div className="relative">
            <svg className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4" fill="none" stroke="currentColor" strokeWidth="2"
              style={{ color: 'var(--text-tertiary)' }} viewBox="0 0 24 24">
              <circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/>
            </svg>
            <input value={q} onChange={e => setQ(e.target.value)} onFocus={() => results.length && setOpen(true)}
              onBlur={() => setTimeout(() => setOpen(false), 200)}
              placeholder="Search teams…"
              className="w-full pl-9 pr-4 py-2 rounded-lg text-sm outline-none"
              style={{ background: 'var(--bg-elevated)', border: '1px solid var(--border-default)', color: 'var(--text-primary)' }} />
          </div>
          <AnimatePresence>
            {open && results.length > 0 && (
              <motion.div initial={{ opacity: 0, y: 4 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: 4 }}
                className="absolute top-full left-0 right-0 mt-1 rounded-xl overflow-hidden z-50"
                style={{ background: 'var(--bg-overlay)', border: '1px solid var(--border-default)', boxShadow: '0 20px 40px rgba(0,0,0,0.5)' }}>
                {results.map(r => {
                  const arch = getArchetype(r.archetype)
                  return (
                    <button key={r.id} onMouseDown={() => go(r.slug)}
                      className="w-full flex items-center gap-3 px-4 py-3 text-left hover:brightness-125 transition-all"
                      style={{ background: 'transparent' }}>
                      {r.badge_url && <img src={r.badge_url} className="w-6 h-6 object-contain" alt="" onError={e => e.target.style.display='none'} />}
                      <div className="flex-1 min-w-0">
                        <p className="text-sm font-medium truncate" style={{ color: 'var(--text-primary)' }}>{r.name}</p>
                        <p className="text-xs" style={{ color: 'var(--text-tertiary)' }}>{r.league}</p>
                      </div>
                      <span className="text-xs px-2 py-0.5 rounded" style={{ background: `${arch.color}20`, color: arch.color, border: `1px solid ${arch.color}40` }}>
                        {arch.icon} {arch.label}
                      </span>
                    </button>
                  )
                })}
              </motion.div>
            )}
          </AnimatePresence>
        </div>

        {/* Nav links */}
        <div className="hidden md:flex items-center gap-1">
          {[['/', 'Home'], ['/archetypes', 'Styles'], ['/drift', 'Drift Feed'], ['/league/premier-league/landscape', 'Landscape']].map(([to, label]) => (
            <Link key={to} to={to} className="px-3 py-1.5 rounded-lg text-sm transition-colors hover:brightness-125"
              style={{ color: 'var(--text-secondary)' }}>{label}</Link>
          ))}
        </div>
      </div>
    </nav>
  )
}
