from fastapi import APIRouter
from db.database import _rows
from services.archetype_config import ARCHETYPES

router = APIRouter()

AXIS_LABELS = {
    "press_intensity":"How Hard They Press","press_height":"Where They Win It Back",
    "possession_dominance":"Do They Keep the Ball?","directness":"Long Ball or Short?",
    "width_of_attack":"Wide or Central?","transition_speed":"Fast on the Counter?",
    "defensive_line_height":"How High Is Their Line?","set_piece_reliance":"Set Piece Specialists?",
}

@router.get("/{league_slug}/landscape")
def get_landscape(league_slug: str, x: str="possession_dominance", y: str="press_intensity", size: str="goals_for"):
    rows = _rows("""
        SELECT t.id,t.name,t.archetype,t.drift_status,t.league_position,t.badge_url,
               td.press_intensity,td.press_height,td.possession_dominance,td.directness,
               td.width_of_attack,td.transition_speed,td.defensive_line_height,td.set_piece_reliance,
               COALESCE(SUM(gv.goals_for),40) as total_goals_for
        FROM teams t
        LEFT JOIN team_dna td ON t.id=td.team_id
        LEFT JOIN gameweek_vectors gv ON t.id=gv.team_id
        WHERE t.league=%s
        GROUP BY t.id,t.name,t.archetype,t.drift_status,t.league_position,t.badge_url,
                 td.press_intensity,td.press_height,td.possession_dominance,td.directness,
                 td.width_of_attack,td.transition_speed,td.defensive_line_height,td.set_piece_reliance
    """, (league_slug,))

    dots = []
    for t in rows:
        arch = ARCHETYPES.get(t.get("archetype",""), {})
        name = t["name"]
        abbr = "".join(w[0] for w in name.split()[:3]).upper()[:3]
        dots.append({
            "id": t["id"], "name": name, "abbr": abbr,
            "archetype": t.get("archetype","HYBRID_ADAPTIVE"),
            "color": arch.get("color","#888"),
            "archetype_label": arch.get("label",""), "archetype_icon": arch.get("icon",""),
            "x": round(float(t.get(x) or 50), 1),
            "y": round(float(t.get(y) or 50), 1),
            "size": round(float(t.get("total_goals_for") or 40), 1),
            "is_drifting": t.get("drift_status") == "drifting",
            "league_position": t.get("league_position"),
            "badge_url": t.get("badge_url"),
        })
    return {
        "league": league_slug, "x_axis": x, "x_axis_label": AXIS_LABELS.get(x,x),
        "y_axis": y, "y_axis_label": AXIS_LABELS.get(y,y),
        "size_metric": size, "teams": dots,
        "available_axes": [{"key":k,"label":v} for k,v in AXIS_LABELS.items()],
    }
