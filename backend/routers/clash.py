"""REMSO Scouting — Clash report router."""
from fastapi import APIRouter, HTTPException
from db.database import get_team, get_team_dna, get_historical_clashes, get_gameweek_vectors
from services.archetype_config import ARCHETYPES
from services.clash_engine import compute_clash_stats, generate_story_bullets
from services.tactical_dna import compute_style_clash_rating, generate_auto_summary, find_style_twins
from routers.teams import enrich_team

router = APIRouter()


@router.get("/{team_a_slug}/{team_b_slug}")
def get_clash_report(team_a_slug: str, team_b_slug: str):
    team_a = get_team(team_a_slug)
    team_b = get_team(team_b_slug)

    if not team_a:
        raise HTTPException(status_code=404, detail=f"Team '{team_a_slug}' not found")
    if not team_b:
        raise HTTPException(status_code=404, detail=f"Team '{team_b_slug}' not found")

    dna_a_row = get_team_dna(team_a["id"])
    dna_b_row = get_team_dna(team_b["id"])

    dna_keys = ["press_intensity", "press_height", "possession_dominance", "directness",
                "width_of_attack", "transition_speed", "defensive_line_height", "set_piece_reliance"]

    dna_a = {k: dna_a_row[k] for k in dna_keys} if dna_a_row else {k: 50.0 for k in dna_keys}
    dna_b = {k: dna_b_row[k] for k in dna_keys} if dna_b_row else {k: 50.0 for k in dna_keys}

    arch_a = team_a.get("archetype", "HYBRID_ADAPTIVE")
    arch_b = team_b.get("archetype", "HYBRID_ADAPTIVE")

    historical = get_historical_clashes(arch_a, arch_b, limit=20)
    stats = compute_clash_stats(historical, arch_a, arch_b)
    style_clash = compute_style_clash_rating(dna_a, dna_b)
    stats["style_clash_rating"] = style_clash

    story = generate_story_bullets(arch_a, arch_b, stats, team_a["name"], team_b["name"])

    # Drift warning
    drift_warning = None
    for team in [team_a, team_b]:
        if team.get("drift_status") == "drifting":
            drift_warning = (
                f"⚠️ {team['name']} have been playing differently in recent weeks than their season average. "
                f"Their style profile might not fully reflect this Clash Report."
            )
            break

    # Historical match cards
    hist_cards = []
    for c in historical[:5]:
        hist_cards.append({
            "team_a": c.get("team_a"),
            "team_b": c.get("team_b"),
            "score_a": c.get("score_a"),
            "score_b": c.get("score_b"),
            "date": c.get("date"),
            "competition": c.get("competition"),
            "style_clash_rating": c.get("style_clash_rating"),
        })

    return {
        "team_a": enrich_team(team_a),
        "team_b": enrich_team(team_b),
        "stats": stats,
        "historical_matches": hist_cards,
        "story_bullets": story,
        "drift_warning": drift_warning,
    }
