// Standard pitch: 700×540 viewBox, top-down attacking half view

export default function PitchSVG({ children, width = 700, height = 540, className = '' }) {
  return (
    <svg viewBox="0 0 700 540" width={width} height={height} className={className}
      style={{ display: 'block' }}>
      {/* Pitch surface */}
      <rect x="0" y="0" width="700" height="540" rx="4" className="pitch-surface" />

      {/* Alternating grass stripes */}
      {[0,1,2,3,4,5,6].map(i => (
        <rect key={i} x={i * 100} y="0" width="100" height="540"
          fill={i % 2 === 0 ? '#0d1f18' : '#0f2219'} />
      ))}

      {/* Outer boundary */}
      <rect x="20" y="20" width="660" height="500" className="pitch-line" />

      {/* Penalty area (large box) */}
      <rect x="180" y="20" width="340" height="174" className="pitch-line" />

      {/* Six-yard box */}
      <rect x="282" y="20" width="136" height="66" className="pitch-line" />

      {/* Goal */}
      <rect x="310" y="6" width="80" height="18" className="pitch-goal" />

      {/* Penalty spot */}
      <circle cx="350" cy="132" r="4" fill="#2d5a40" />

      {/* Penalty arc */}
      <path d="M 270 194 A 80 80 0 0 1 430 194" className="pitch-line" />

      {/* Centre line */}
      <line x1="20" y1="520" x2="680" y2="520" className="pitch-line" />

      {/* Centre arc (partial) */}
      <path d="M 200 520 A 150 150 0 0 1 500 520" className="pitch-line" />

      {/* Corner arcs */}
      <path d="M 20 40 A 12 12 0 0 1 32 20" className="pitch-line" />
      <path d="M 680 40 A 12 12 0 0 0 668 20" className="pitch-line" />
      <path d="M 20 500 A 12 12 0 0 0 32 520" className="pitch-line" />
      <path d="M 680 500 A 12 12 0 0 1 668 520" className="pitch-line" />

      {children}
    </svg>
  )
}
