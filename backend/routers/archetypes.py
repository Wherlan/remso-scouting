"""REMSO Scouting — Archetypes router."""
from fastapi import APIRouter
from services.archetype_config import ARCHETYPES
from db.database import get_all_teams, get_conn

router = APIRouter()


@router.get("/")
def get_all_archetypes():
    conn = get_conn()
    result = []
    for arch_id, arch in ARCHETYPES.items():
        teams = conn.execute(
            "SELECT id, name, slug, badge_url FROM teams WHERE archetype = ?",
            (arch_id,)
        ).fetchall()
        
        # Compute W/D/L from gameweek vectors
        stats = conn.execute("""
            SELECT 
                SUM(CASE WHEN result='W' THEN 1 ELSE 0 END) as wins,
                SUM(CASE WHEN result='D' THEN 1 ELSE 0 END) as draws,
                SUM(CASE WHEN result='L' THEN 1 ELSE 0 END) as losses
            FROM gameweek_vectors gv
            JOIN teams t ON gv.team_id = t.id
            WHERE t.archetype = ?
        """, (arch_id,)).fetchone()
        
        result.append({
            **arch,
            "teams": [dict(t) for t in teams],
            "wins": stats["wins"] or 0,
            "draws": stats["draws"] or 0,
            "losses": stats["losses"] or 0,
        })
    conn.close()
    return result


@router.get("/win-rates")
def get_archetype_win_rates():
    conn = get_conn()
    rows = conn.execute("""
        SELECT t.archetype,
               COUNT(*) as games,
               SUM(CASE WHEN gv.result='W' THEN 1 ELSE 0 END) as wins,
               ROUND(AVG(CASE WHEN gv.result='W' THEN 1.0 ELSE 0.0 END) * 100, 1) as win_pct
        FROM gameweek_vectors gv
        JOIN teams t ON gv.team_id = t.id
        WHERE t.archetype IS NOT NULL
        GROUP BY t.archetype
        ORDER BY win_pct DESC
    """).fetchall()
    conn.close()
    
    result = []
    for r in rows:
        arch = ARCHETYPES.get(r["archetype"], {})
        result.append({
            "archetype": r["archetype"],
            "label": arch.get("label", r["archetype"]),
            "color": arch.get("color", "#888"),
            "icon": arch.get("icon", ""),
            "games": r["games"],
            "wins": r["wins"],
            "win_pct": r["win_pct"],
        })
    return result
