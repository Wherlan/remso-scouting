"""REMSO Scouting — Teams router."""
from fastapi import APIRouter, HTTPException
from db.database import get_team, get_all_teams, get_team_dna, get_gameweek_vectors, get_manager_eras, get_conn
from services.archetype_config import ARCHETYPES
from services.tactical_dna import generate_auto_summary, find_style_twins, classify_archetype

router = APIRouter()


def enrich_team(team: dict) -> dict:
    if not team:
        return team
    dna_row = get_team_dna(team["id"])
    arch = ARCHETYPES.get(team.get("archetype", ""), {})
    dna = None
    if dna_row:
        dna = {k: dna_row[k] for k in ["press_intensity", "press_height", "possession_dominance",
                                         "directness", "width_of_attack", "transition_speed",
                                         "defensive_line_height", "set_piece_reliance"]}
    
    auto_summary = ""
    if dna:
        auto_summary = generate_auto_summary(team["name"], dna, team.get("archetype", ""))
    
    return {
        **team,
        "dna": dna,
        "archetype_label": arch.get("label"),
        "archetype_color": arch.get("color"),
        "archetype_icon": arch.get("icon"),
        "archetype_tagline": arch.get("tagline"),
        "auto_summary": auto_summary,
    }


@router.get("/{team_id}")
def get_team_profile(team_id: str):
    team = get_team(team_id)
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    
    enriched = enrich_team(team)
    
    # Find style twins
    conn = get_conn()
    all_dna_rows = conn.execute("SELECT * FROM team_dna").fetchall()
    all_teams_rows = conn.execute("SELECT id, name, slug, archetype, badge_url, league FROM teams").fetchall()
    conn.close()
    
    all_dna = [dict(r) for r in all_dna_rows]
    all_teams_map = {r["id"]: dict(r) for r in all_teams_rows}
    
    twins_raw = find_style_twins(team["id"], all_dna, top_n=4)
    style_twins = []
    for t in twins_raw:
        t_info = all_teams_map.get(t["team_id"], {})
        arch = ARCHETYPES.get(t_info.get("archetype", ""), {})
        style_twins.append({
            **t_info,
            "similarity": t["similarity"],
            "archetype_label": arch.get("label"),
            "archetype_color": arch.get("color"),
            "archetype_icon": arch.get("icon"),
        })
    
    enriched["style_twins"] = style_twins
    return enriched


@router.get("/{team_id}/timeline")
def get_team_timeline(team_id: str):
    team = get_team(team_id)
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    vectors = get_gameweek_vectors(team_id)
    eras = get_manager_eras(team_id)
    return {"vectors": vectors, "manager_eras": eras}


@router.get("/{team_id}/managers")
def get_team_managers(team_id: str):
    team = get_team(team_id)
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    eras = get_manager_eras(team_id)
    enriched = []
    for era in eras:
        arch = ARCHETYPES.get(era.get("archetype", ""), {})
        enriched.append({
            **era,
            "archetype_label": arch.get("label"),
            "archetype_color": arch.get("color"),
            "archetype_icon": arch.get("icon"),
        })
    return enriched
