export const ARCHETYPES = {
  GEGENPRESSER: { id: 'GEGENPRESSER', label: 'The Hunters', icon: '⚡', color: '#EF4444',
    tagline: 'They never stop running. Win the ball back in seconds.',
    fan_description: 'Think Liverpool under Klopp. The moment they lose the ball, the whole team sprints to win it back. Exhausting to play against.',
    examples: ['Liverpool (Slot)', 'Bayer Leverkusen', 'Brighton'] },
  POSSESSION_CONTROLLER: { id: 'POSSESSION_CONTROLLER', label: 'The Dominators', icon: '🔵', color: '#3B82F6',
    tagline: 'They suffocate you with the ball. You never get a touch.',
    fan_description: 'Think Guardiola\'s City or peak Barcelona. They keep the ball for so long that opponents get frustrated. Football as chess.',
    examples: ['Man City', 'Barcelona', 'Arsenal'] },
  DIRECT_COUNTER: { id: 'DIRECT_COUNTER', label: 'The Counter-Punchers', icon: '🎯', color: '#F59E0B',
    tagline: 'Let you have the ball. Then hit you on the break.',
    fan_description: 'Think Atletico Madrid or early Mourinho teams. Sit deep, absorb pressure, then one pass, two touches, goal.',
    examples: ['Atletico Madrid', 'Leicester City (2016)', 'Real Madrid'] },
  LOW_BLOCK_DEFENSIVE: { id: 'LOW_BLOCK_DEFENSIVE', label: 'The Fortress', icon: '🛡️', color: '#6B7280',
    tagline: 'Incredibly hard to break down. Dangerous from dead balls.',
    fan_description: 'Think Burnley or Allardyce teams. Everyone behind the ball. 11 men defending. Your best chance? A set piece.',
    examples: ['Burnley', 'Crystal Palace (Allardyce)', 'Udinese'] },
  WIDE_AND_DIRECT: { id: 'WIDE_AND_DIRECT', label: 'The Wing Warriors', icon: '↔️', color: '#10B981',
    tagline: 'Stretch the pitch. Cross early. Win in the air.',
    fan_description: 'Think old-school Wolves or West Ham. Wide players drive flanks and whip crosses in. Physical, direct, dangerous.',
    examples: ['Wolves (Nuno era)', 'West Ham', 'Fiorentina'] },
  HYBRID_ADAPTIVE: { id: 'HYBRID_ADAPTIVE', label: 'The Chameleons', icon: '🔄', color: '#8B5CF6',
    tagline: 'No fixed identity. They become whoever they need to be.',
    fan_description: 'The trickiest teams to analyse — they shift shape based on the opponent. Real Madrid are the best example.',
    examples: ['Real Madrid', 'PSG', 'Bayern Munich'] },
}

export const DNA_AXES = [
  { key: 'press_intensity', label: 'How Hard They Press', short: 'Press' },
  { key: 'press_height', label: 'Where They Win It Back', short: 'Height' },
  { key: 'possession_dominance', label: 'Do They Keep the Ball?', short: 'Poss.' },
  { key: 'directness', label: 'Long Ball or Short?', short: 'Direct' },
  { key: 'width_of_attack', label: 'Wide or Central?', short: 'Width' },
  { key: 'transition_speed', label: 'Fast on the Counter?', short: 'Transition' },
  { key: 'defensive_line_height', label: 'How High Is Their Line?', short: 'Line' },
  { key: 'set_piece_reliance', label: 'Set Piece Specialists?', short: 'Set Pieces' },
]

export const getArchetype = (id) => ARCHETYPES[id] || ARCHETYPES.HYBRID_ADAPTIVE

export const FORM_COLORS = { W: '#22C55E', D: '#F59E0B', L: '#EF4444' }
