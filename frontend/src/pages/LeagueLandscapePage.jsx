import LeagueLandscape from '../components/LeagueLandscape.jsx'

export default function LeagueLandscapePage() {
  return (
    <div style={{ maxWidth: 1200, margin: '0 auto', padding: '36px 20px 60px' }}>
      <div style={{ marginBottom: 32 }}>
        <h1 style={{ fontFamily: '"Bebas Neue"', fontSize: 'clamp(36px, 6vw, 56px)', letterSpacing: 4, color: 'var(--text-primary)', marginBottom: 8 }}>
          LEAGUE STYLE LANDSCAPE
        </h1>
        <p style={{ fontSize: 15, color: 'var(--text-secondary)', maxWidth: 620 }}>
          See the whole Premier League at once. Teams that cluster play similarly. Teams far apart play nothing alike. Click any dot to view that team's profile.
        </p>
      </div>
      <LeagueLandscape league="premier-league" />
    </div>
  )
}
