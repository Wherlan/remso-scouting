import { useState, useEffect } from 'react'
import * as api from '../utils/api.js'

const useData = (fetcher, deps = []) => {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  useEffect(() => {
    setLoading(true)
    fetcher().then(d => { setData(d); setLoading(false) }).catch(e => { setError(e); setLoading(false) })
  }, deps)
  return { data, loading, error }
}

export const useTeam = (slug) => useData(() => api.fetchTeam(slug), [slug])
export const useTimeline = (slug) => useData(() => api.fetchTimeline(slug), [slug])
export const useManagers = (slug) => useData(() => api.fetchManagers(slug), [slug])
export const useClash = (a, b) => useData(() => api.fetchClash(a, b), [a, b])
export const useArchetypes = () => useData(api.fetchArchetypes)
export const useArchetypeWinRates = () => useData(api.fetchArchetypeWinRates)
export const useFixtures = () => useData(api.fetchFixtures)
export const useDrift = () => useData(api.fetchDrift)
export const useLandscape = (league, x, y, size) => useData(() => api.fetchLandscape(league, x, y, size), [league, x, y, size])

export const useShots = (slug, filter) => {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  useEffect(() => {
    setLoading(true)
    api.fetchShots(slug, filter).then(d => { setData(d); setLoading(false) }).catch(() => setLoading(false))
  }, [slug, filter])
  return { data, loading }
}

export const usePositions = (matchId, team) => {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  useEffect(() => {
    if (!matchId) return
    setLoading(true)
    api.fetchPositions(matchId, team).then(d => { setData(d); setLoading(false) }).catch(() => setLoading(false))
  }, [matchId, team])
  return { data, loading }
}
