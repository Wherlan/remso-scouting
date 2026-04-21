"""
REMSO Scouting — Admin router
Endpoints to trigger live data refreshes manually or via cron.
Protect these with a secret token in production.
"""
import os
from fastapi import APIRouter, HTTPException, Header
from typing import Optional

router = APIRouter()

ADMIN_SECRET = os.environ.get("ADMIN_SECRET", "remso-dev-secret")


def _check_auth(token: Optional[str]):
    if token != f"Bearer {ADMIN_SECRET}":
        raise HTTPException(status_code=401, detail="Unauthorized")


@router.post("/refresh/league/{league_slug}")
def refresh_league(league_slug: str, authorization: Optional[str] = Header(None)):
    """Trigger a full FBref scrape for a league. Call this weekly via cron."""
    _check_auth(authorization)
    from services.live_data import refresh_league_from_fbref
    result = refresh_league_from_fbref(league_slug)
    if "error" in result:
        raise HTTPException(status_code=500, detail=result["error"])
    return result


@router.post("/refresh/team/{team_id}")
def refresh_team(team_id: str, league: str = "premier-league",
                 authorization: Optional[str] = Header(None)):
    """Force-refresh a single team's data."""
    _check_auth(authorization)
    from services.live_data import refresh_team_if_stale
    from db.database import is_data_stale
    from db.database import _row
    # Force stale
    refreshed = refresh_team_if_stale(team_id, league)
    return {"team_id": team_id, "refreshed": refreshed}


@router.get("/status")
def status(authorization: Optional[str] = Header(None)):
    """Check DB status and scrape log."""
    _check_auth(authorization)
    from db.database import _rows, _row
    teams = _rows("SELECT id, name, archetype, drift_status FROM teams")
    recent_logs = _rows(
        "SELECT team_id, source, status, message, ran_at FROM scrape_log ORDER BY ran_at DESC LIMIT 20"
    )
    return {"teams_count": len(teams), "teams": teams, "recent_scrape_log": recent_logs}


@router.post("/seed")
def run_seed(authorization: Optional[str] = Header(None)):
    """Re-run seed data (useful after first deploy to Postgres)."""
    _check_auth(authorization)
    import subprocess, sys
    result = subprocess.run(
        [sys.executable, "seed_data.py"],
        capture_output=True, text=True,
        cwd=os.path.dirname(os.path.dirname(__file__))
    )
    return {
        "stdout": result.stdout[-2000:],
        "stderr": result.stderr[-1000:],
        "returncode": result.returncode
    }
