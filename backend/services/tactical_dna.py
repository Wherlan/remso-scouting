"""
REMSO Scouting — Tactical DNA computation and archetype classification.
"""
import math
from typing import Dict, List, Optional
from .archetype_config import ARCHETYPES, AXES

DNA_KEYS = list(AXES.keys())


def classify_archetype(dna: Dict[str, float]) -> str:
    """Classify a DNA vector into one of the 6 archetypes using cosine similarity."""
    archetype_centroids = {
        "GEGENPRESSER": {"press_intensity": 82, "press_height": 78, "possession_dominance": 44, "directness": 38, "width_of_attack": 55, "transition_speed": 76, "defensive_line_height": 68, "set_piece_reliance": 30},
        "POSSESSION_CONTROLLER": {"press_intensity": 65, "press_height": 72, "possession_dominance": 68, "directness": 28, "width_of_attack": 48, "transition_speed": 52, "defensive_line_height": 72, "set_piece_reliance": 28},
        "DIRECT_COUNTER": {"press_intensity": 38, "press_height": 35, "possession_dominance": 34, "directness": 74, "width_of_attack": 52, "transition_speed": 78, "defensive_line_height": 32, "set_piece_reliance": 42},
        "LOW_BLOCK_DEFENSIVE": {"press_intensity": 30, "press_height": 28, "possession_dominance": 36, "directness": 62, "width_of_attack": 45, "transition_speed": 48, "defensive_line_height": 25, "set_piece_reliance": 68},
        "WIDE_AND_DIRECT": {"press_intensity": 52, "press_height": 48, "possession_dominance": 38, "directness": 68, "width_of_attack": 82, "transition_speed": 58, "defensive_line_height": 45, "set_piece_reliance": 62},
        "HYBRID_ADAPTIVE": {"press_intensity": 55, "press_height": 55, "possession_dominance": 55, "directness": 55, "width_of_attack": 55, "transition_speed": 55, "defensive_line_height": 55, "set_piece_reliance": 45},
    }
    
    best = "HYBRID_ADAPTIVE"
    best_sim = -1
    
    for arch_id, centroid in archetype_centroids.items():
        sim = cosine_similarity(dna, centroid)
        if sim > best_sim:
            best_sim = sim
            best = arch_id
    
    return best


def cosine_similarity(a: Dict[str, float], b: Dict[str, float]) -> float:
    keys = [k for k in DNA_KEYS if k in a and k in b]
    if not keys:
        return 0.0
    dot = sum(a[k] * b[k] for k in keys)
    mag_a = math.sqrt(sum(a[k] ** 2 for k in keys))
    mag_b = math.sqrt(sum(b[k] ** 2 for k in keys))
    if mag_a == 0 or mag_b == 0:
        return 0.0
    return dot / (mag_a * mag_b)


def euclidean_distance(a: Dict[str, float], b: Dict[str, float]) -> float:
    keys = [k for k in DNA_KEYS if k in a and k in b]
    return math.sqrt(sum((a[k] - b[k]) ** 2 for k in keys))


def find_style_twins(team_id: str, all_teams_dna: List[Dict], top_n: int = 4) -> List[Dict]:
    """Find the most similar teams by DNA vector."""
    target = next((t for t in all_teams_dna if t['team_id'] == team_id), None)
    if not target:
        return []
    
    target_dna = {k: target[k] for k in DNA_KEYS if k in target}
    
    similarities = []
    for team in all_teams_dna:
        if team['team_id'] == team_id:
            continue
        team_dna = {k: team[k] for k in DNA_KEYS if k in team}
        sim = cosine_similarity(target_dna, team_dna)
        similarities.append({"team_id": team['team_id'], "similarity": sim})
    
    similarities.sort(key=lambda x: x['similarity'], reverse=True)
    return similarities[:top_n]


def compute_style_clash_rating(dna_a: Dict[str, float], dna_b: Dict[str, float]) -> float:
    """
    Compute style clash rating (0-10): how different two teams play.
    0 = mirror images, 10 = completely different approaches.
    """
    dist = euclidean_distance(dna_a, dna_b)
    # Normalize: max possible distance between any two vectors (all axes 0 vs 100) = sqrt(8 * 100^2) ≈ 282
    max_dist = math.sqrt(len(DNA_KEYS) * 100 ** 2)
    normalized = min(1.0, dist / max_dist)
    return round(normalized * 10, 1)


def average_dna(vectors: List[Dict]) -> Dict[str, float]:
    if not vectors:
        return {k: 50.0 for k in DNA_KEYS}
    result = {}
    for key in DNA_KEYS:
        vals = [v[key] for v in vectors if key in v and v[key] is not None]
        result[key] = sum(vals) / len(vals) if vals else 50.0
    return result


def generate_auto_summary(team_name: str, dna: Dict[str, float], archetype: str) -> str:
    """Generate a one-line plain-English team summary from DNA."""
    summaries = []
    
    pi = dna.get("press_intensity", 50)
    pd = dna.get("possession_dominance", 50)
    di = dna.get("directness", 50)
    wa = dna.get("width_of_attack", 50)
    sp = dna.get("set_piece_reliance", 50)
    
    # Calculate percentile-like descriptions
    if pi > 70:
        press_pct = int(50 + (pi - 70) / 30 * 49)
        summaries.append(f"press harder than {press_pct}% of European teams")
    elif pi < 35:
        summaries.append("rarely press high up the pitch")
    
    if pd > 62:
        summaries.append("dominate possession")
    elif di > 65:
        summaries.append("prefer playing direct and fast")
    
    if wa > 70:
        summaries.append("love attacking down the wings")
    
    if sp > 60:
        summaries.append("rely heavily on set pieces to score")
    
    if summaries:
        return f"{team_name} {', '.join(summaries[:-1])}{' and ' + summaries[-1] if len(summaries) > 1 else summaries[0]}."
    
    return f"{team_name} are a balanced side with no dominant tactical trait."


def detect_drift(recent_vectors: List[Dict], season_vectors: List[Dict]) -> Dict:
    """Detect if a team's style has shifted significantly in recent games."""
    if len(recent_vectors) < 3 or len(season_vectors) < 8:
        return {"is_drifting": False, "status": "stable"}
    
    recent_dna = average_dna(recent_vectors[-5:])
    season_dna = average_dna(season_vectors)
    
    axis_deltas = {}
    for key in DNA_KEYS:
        delta = recent_dna[key] - season_dna[key]
        axis_deltas[key] = round(delta, 1)
    
    max_delta = max(abs(v) for v in axis_deltas.values())
    
    if max_delta > 12:
        top_changes = sorted(axis_deltas.items(), key=lambda x: abs(x[1]), reverse=True)[:3]
        return {
            "is_drifting": True,
            "status": "drifting",
            "max_delta": max_delta,
            "top_changes": top_changes,
            "recent_archetype": classify_archetype(recent_dna),
            "season_archetype": classify_archetype(season_dna),
        }
    
    return {"is_drifting": False, "status": "stable"}
