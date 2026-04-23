from fastapi import APIRouter, HTTPException
from db.database import get_team, get_team_dna, get_gameweek_vectors, get_manager_eras, _rows
from services.archetype_config import ARCHETYPES
from services.tactical_dna import generate_auto_summary, find_style_twins

router = APIRouter()

def enrich_team(team: dict) -> dict:
    if not team:
        return team
    dna_row = get_team_dna(team["id"])
    arch = ARCHETYPES.get(team.get("archetype",""), {})
    dna = None
    if dna_row:
        keys = ["press_intensity","press_height","possession_dominance","directness",
                "width_of_attack","transition_speed","defensive_line_height","set_piece_reliance"]
        dna = {k: dna_row[k] for k in keys if k in dna_row}
    return {
        **team, "dna": dna,
        "archetype_label": arch.get("label"),
        "archetype_color": arch.get("color"),
        "archetype_icon": arch.get("icon"),
        "archetype_tagline": arch.get("tagline"),
        "auto_summary": generate_auto_summary(team["name"], dna, team.get("archetype","")) if dna else "",
    }

@router.get("/{team_id}")
def get_team_profile(team_id: str):
    team = get_team(team_id)
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    enriched = enrich_team(team)

    all_dna = _rows("SELECT * FROM team_dna")
    all_teams = {r["id"]: r for r in _rows("SELECT id,name,slug,archetype,badge_url,league FROM teams")}
    twins_raw = find_style_twins(team["id"], all_dna, top_n=4)
    style_twins = []
    for t in twins_raw:
        info = all_teams.get(t["team_id"], {})
        arch = ARCHETYPES.get(info.get("archetype",""), {})
        style_twins.append({**info, "similarity": t["similarity"],
                            "archetype_label": arch.get("label"),
                            "archetype_color": arch.get("color"),
                            "archetype_icon": arch.get("icon")})
    enriched["style_twins"] = style_twins
    return enriched

@router.get("/{team_id}/timeline")
def get_team_timeline(team_id: str):
    team = get_team(team_id)
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    return {"vectors": get_gameweek_vectors(team_id), "manager_eras": get_manager_eras(team_id)}

@router.get("/{team_id}/managers")
def get_team_managers(team_id: str):
    team = get_team(team_id)
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    eras = get_manager_eras(team_id)
    return [{**e, "archetype_label": ARCHETYPES.get(e.get("archetype",""),{}).get("label"),
             "archetype_color": ARCHETYPES.get(e.get("archetype",""),{}).get("color"),
             "archetype_icon": ARCHETYPES.get(e.get("archetype",""),{}).get("icon")} for e in eras]
