"""REMSO Scouting — Drift feed router."""
from fastapi import APIRouter
from db.database import get_conn
from services.archetype_config import ARCHETYPES
from services.tactical_dna import detect_drift, average_dna

router = APIRouter()

DNA_KEYS = ["press_intensity", "press_height", "possession_dominance", "directness",
            "width_of_attack", "transition_speed", "defensive_line_height", "set_piece_reliance"]

AXIS_LABELS = {
    "press_intensity": "Pressing intensity",
    "press_height": "Press height",
    "possession_dominance": "Possession",
    "directness": "Directness",
    "width_of_attack": "Width of attack",
    "transition_speed": "Counter speed",
    "defensive_line_height": "Defensive line",
    "set_piece_reliance": "Set piece reliance",
}


@router.get("/")
def get_drift_feed():
    conn = get_conn()
    teams = conn.execute("SELECT * FROM teams").fetchall()

    drift_alerts = []
    for team in teams:
        vectors = conn.execute(
            "SELECT * FROM gameweek_vectors WHERE team_id = ? ORDER BY gameweek ASC",
            (team["id"],)
        ).fetchall()
        vectors = [dict(v) for v in vectors]

        if len(vectors) < 8:
            continue

        result = detect_drift(vectors[-5:], vectors)
        if result["is_drifting"]:
            arch_now = result.get("recent_archetype", team["archetype"])
            arch_before = result.get("season_archetype", team["archetype"])
            arch_now_info = ARCHETYPES.get(arch_now, {})
            arch_before_info = ARCHETYPES.get(arch_before, {})

            axes_changed = []
            for axis, delta in result.get("top_changes", []):
                direction = "↑" if delta > 0 else "↓"
                axes_changed.append({
                    "axis": axis,
                    "label": AXIS_LABELS.get(axis, axis),
                    "delta": delta,
                    "direction": direction,
                })

            drift_alerts.append({
                "team_id": team["id"],
                "team_name": team["name"],
                "team_slug": team["slug"],
                "badge_url": team["badge_url"],
                "archetype_before": arch_before,
                "archetype_before_label": arch_before_info.get("label"),
                "archetype_before_color": arch_before_info.get("color"),
                "archetype_now": arch_now,
                "archetype_now_label": arch_now_info.get("label"),
                "archetype_now_color": arch_now_info.get("color"),
                "axes_changed": axes_changed,
                "probable_cause": _infer_cause(arch_before, arch_now),
                "gameweeks_ago": 5,
            })

    conn.close()
    return drift_alerts


def _infer_cause(before: str, after: str) -> str:
    transitions = {
        ("GEGENPRESSER", "POSSESSION_CONTROLLER"): "Possible tactical shift to preserve players mid-season",
        ("POSSESSION_CONTROLLER", "DIRECT_COUNTER"): "May be responding to injury to key creative players",
        ("LOW_BLOCK_DEFENSIVE", "DIRECT_COUNTER"): "Likely new manager or tactical tweak for survival",
        ("DIRECT_COUNTER", "GEGENPRESSER"): "Could be chasing games after a poor run of results",
        ("WIDE_AND_DIRECT", "GEGENPRESSER"): "Winger injuries forcing a more central, pressing approach",
    }
    return transitions.get((before, after), "Style shift detected — possibly tactical or personnel-driven")
