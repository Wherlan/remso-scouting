from fastapi import APIRouter
from db.database import _rows
from services.archetype_config import ARCHETYPES

router = APIRouter()

@router.get("/")
def get_all_archetypes():
    result = []
    for arch_id, arch in ARCHETYPES.items():
        teams = _rows("SELECT id,name,slug,badge_url FROM teams WHERE archetype=%s", (arch_id,))
        stats = _rows("""
            SELECT
                SUM(CASE WHEN gv.result='W' THEN 1 ELSE 0 END) as wins,
                SUM(CASE WHEN gv.result='D' THEN 1 ELSE 0 END) as draws,
                SUM(CASE WHEN gv.result='L' THEN 1 ELSE 0 END) as losses
            FROM gameweek_vectors gv
            JOIN teams t ON gv.team_id=t.id
            WHERE t.archetype=%s
        """, (arch_id,))
        s = stats[0] if stats else {}
        result.append({**arch, "teams": teams,
                       "wins": s.get("wins") or 0,
                       "draws": s.get("draws") or 0,
                       "losses": s.get("losses") or 0})
    return result

@router.get("/win-rates")
def get_archetype_win_rates():
    rows = _rows("""
        SELECT t.archetype,
               COUNT(*) as games,
               SUM(CASE WHEN gv.result='W' THEN 1 ELSE 0 END) as wins,
               ROUND(AVG(CASE WHEN gv.result='W' THEN 1.0 ELSE 0.0 END)*100,1) as win_pct
        FROM gameweek_vectors gv
        JOIN teams t ON gv.team_id=t.id
        WHERE t.archetype IS NOT NULL
        GROUP BY t.archetype
        ORDER BY win_pct DESC
    """)
    result = []
    for r in rows:
        arch = ARCHETYPES.get(r["archetype"], {})
        result.append({**r, "label": arch.get("label",""), "color": arch.get("color","#888"), "icon": arch.get("icon","")})
    return result
