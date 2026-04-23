from fastapi import APIRouter
from db.database import _rows
from services.archetype_config import ARCHETYPES
from services.tactical_dna import detect_drift

router = APIRouter()

AXIS_LABELS = {
    "press_intensity":"Pressing intensity","press_height":"Press height",
    "possession_dominance":"Possession","directness":"Directness",
    "width_of_attack":"Width of attack","transition_speed":"Counter speed",
    "defensive_line_height":"Defensive line","set_piece_reliance":"Set piece reliance"
}

CAUSES = {
    ("GEGENPRESSER","POSSESSION_CONTROLLER"): "Possible tactical shift to preserve players mid-season",
    ("POSSESSION_CONTROLLER","DIRECT_COUNTER"): "May be responding to injury to key creative players",
    ("LOW_BLOCK_DEFENSIVE","DIRECT_COUNTER"): "Likely new manager or tactical tweak for survival",
    ("DIRECT_COUNTER","GEGENPRESSER"): "Could be chasing games after a poor run of results",
}

@router.get("/")
def get_drift_feed():
    teams = _rows("SELECT * FROM teams")
    alerts = []
    for team in teams:
        vectors = _rows(
            "SELECT * FROM gameweek_vectors WHERE team_id=%s ORDER BY gameweek ASC",
            (team["id"],)
        )
        if len(vectors) < 8:
            continue
        result = detect_drift(vectors[-5:], vectors)
        if not result["is_drifting"]:
            continue
        arch_now = result.get("recent_archetype", team["archetype"])
        arch_before = result.get("season_archetype", team["archetype"])
        axes_changed = [
            {"axis": ax, "label": AXIS_LABELS.get(ax, ax), "delta": dv,
             "direction": "↑" if dv > 0 else "↓"}
            for ax, dv in result.get("top_changes", [])
        ]
        an = ARCHETYPES.get(arch_now, {})
        ab = ARCHETYPES.get(arch_before, {})
        alerts.append({
            "team_id": team["id"], "team_name": team["name"], "team_slug": team["slug"],
            "badge_url": team.get("badge_url"),
            "archetype_before": arch_before, "archetype_before_label": ab.get("label"),
            "archetype_before_color": ab.get("color"),
            "archetype_now": arch_now, "archetype_now_label": an.get("label"),
            "archetype_now_color": an.get("color"),
            "axes_changed": axes_changed,
            "probable_cause": CAUSES.get((arch_before, arch_now), "Style shift detected — possibly tactical or personnel-driven"),
            "gameweeks_ago": 5,
        })
    return alerts
