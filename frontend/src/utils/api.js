import axios from 'axios'

// In production the frontend is served from a different domain to the backend.
// Set VITE_API_URL in your frontend environment on Render/Vercel.
// Locally the vite proxy handles /api → localhost:8000 automatically.
const BASE = import.meta.env.VITE_API_URL ? `${import.meta.env.VITE_API_URL}/api` : '/api'

const api = axios.create({ baseURL: BASE, timeout: 15000 })

export const fetchTeam = (slug) => api.get(`/team/${slug}`).then(r => r.data)
export const fetchTimeline = (slug) => api.get(`/team/${slug}/timeline`).then(r => r.data)
export const fetchManagers = (slug) => api.get(`/team/${slug}/managers`).then(r => r.data)
export const fetchClash = (a, b) => api.get(`/clash/${a}/${b}`).then(r => r.data)
export const fetchArchetypes = () => api.get('/archetypes/').then(r => r.data)
export const fetchArchetypeWinRates = () => api.get('/archetypes/win-rates').then(r => r.data)
export const fetchFixtures = () => api.get('/fixtures/upcoming').then(r => r.data)
export const fetchDrift = () => api.get('/drift/').then(r => r.data)
export const fetchShots = (slug, filter) => api.get(`/team/${slug}/shots`, { params: { filter } }).then(r => r.data)
export const fetchPositions = (matchId, team) => api.get(`/match/${matchId}/positions`, { params: { team } }).then(r => r.data)
export const fetchHeatmap = (matchId, player) => api.get(`/match/${matchId}/heatmap/${player}`).then(r => r.data)
export const fetchLandscape = (league, x, y, size) => api.get(`/league/${league}/landscape`, { params: { x, y, size } }).then(r => r.data)
export const searchTeams = (q) => api.get('/search', { params: { q } }).then(r => r.data)
