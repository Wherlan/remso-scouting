"""REMSO Scouting — Shot map router."""
from fastapi import APIRouter, Query
from typing import Optional
import json

router = APIRouter()

MOCK_SHOTS = {
    "arsenal": {
        "team": "arsenal", "season": "2024/25",
        "summary": {"total_shots": 412, "total_xg": 58.4, "goals": 62, "shots_on_target": 168,
                    "avg_xg_per_shot": 0.142, "from_open_play_pct": 0.71, "from_set_pieces_pct": 0.29},
        "shots": [
            {"id": "s1", "x": 78, "y": 48, "xg": 0.31, "result": "Goal", "minute": 22, "situation": "OpenPlay", "shot_type": "RightFoot", "date": "2024-09-21", "opponent": "Tottenham"},
            {"id": "s2", "x": 55, "y": 39, "xg": 0.08, "result": "SavedShot", "minute": 67, "situation": "OpenPlay", "shot_type": "LeftFoot", "date": "2024-10-05", "opponent": "Man City"},
            {"id": "s3", "x": 88, "y": 52, "xg": 0.62, "result": "Goal", "minute": 34, "situation": "SetPiece", "shot_type": "Head", "date": "2024-10-19", "opponent": "Chelsea"},
            {"id": "s4", "x": 72, "y": 45, "xg": 0.18, "result": "MissedShots", "minute": 14, "situation": "OpenPlay", "shot_type": "RightFoot", "date": "2024-11-02", "opponent": "Newcastle"},
            {"id": "s5", "x": 82, "y": 50, "xg": 0.45, "result": "Goal", "minute": 56, "situation": "OpenPlay", "shot_type": "LeftFoot", "date": "2024-11-09", "opponent": "West Ham"},
            {"id": "s6", "x": 60, "y": 30, "xg": 0.05, "result": "BlockedShot", "minute": 72, "situation": "OpenPlay", "shot_type": "RightFoot", "date": "2024-11-09", "opponent": "West Ham"},
            {"id": "s7", "x": 90, "y": 47, "xg": 0.72, "result": "Goal", "minute": 89, "situation": "OpenPlay", "shot_type": "RightFoot", "date": "2024-11-23", "opponent": "Brighton"},
            {"id": "s8", "x": 75, "y": 55, "xg": 0.22, "result": "SavedShot", "minute": 38, "situation": "OpenPlay", "shot_type": "Head", "date": "2024-12-01", "opponent": "Liverpool"},
            {"id": "s9", "x": 65, "y": 40, "xg": 0.09, "result": "MissedShots", "minute": 44, "situation": "OpenPlay", "shot_type": "LeftFoot", "date": "2024-12-07", "opponent": "Everton"},
            {"id": "s10", "x": 85, "y": 53, "xg": 0.55, "result": "Goal", "minute": 18, "situation": "SetPiece", "shot_type": "Head", "date": "2024-12-14", "opponent": "Brentford"},
            {"id": "s11", "x": 77, "y": 43, "xg": 0.25, "result": "SavedShot", "minute": 63, "situation": "OpenPlay", "shot_type": "RightFoot", "date": "2024-12-21", "opponent": "Wolves"},
            {"id": "s12", "x": 93, "y": 48, "xg": 0.81, "result": "Goal", "minute": 7, "situation": "OpenPlay", "shot_type": "RightFoot", "date": "2025-01-04", "opponent": "Crystal Palace"},
            {"id": "s13", "x": 58, "y": 60, "xg": 0.04, "result": "MissedShots", "minute": 52, "situation": "OpenPlay", "shot_type": "LeftFoot", "date": "2025-01-11", "opponent": "Fulham"},
            {"id": "s14", "x": 80, "y": 46, "xg": 0.38, "result": "Goal", "minute": 77, "situation": "OpenPlay", "shot_type": "RightFoot", "date": "2025-01-18", "opponent": "Nottm Forest"},
            {"id": "s15", "x": 70, "y": 35, "xg": 0.12, "result": "BlockedShot", "minute": 31, "situation": "OpenPlay", "shot_type": "RightFoot", "date": "2025-01-25", "opponent": "Aston Villa"},
            {"id": "s16", "x": 84, "y": 49, "xg": 0.48, "result": "Goal", "minute": 45, "situation": "OpenPlay", "shot_type": "LeftFoot", "date": "2025-02-01", "opponent": "Man Utd"},
            {"id": "s17", "x": 62, "y": 25, "xg": 0.06, "result": "MissedShots", "minute": 19, "situation": "OpenPlay", "shot_type": "RightFoot", "date": "2025-02-08", "opponent": "Bournemouth"},
            {"id": "s18", "x": 87, "y": 51, "xg": 0.64, "result": "Goal", "minute": 82, "situation": "SetPiece", "shot_type": "Head", "date": "2025-02-15", "opponent": "Leicester"},
            {"id": "s19", "x": 74, "y": 44, "xg": 0.19, "result": "SavedShot", "minute": 28, "situation": "OpenPlay", "shot_type": "RightFoot", "date": "2025-02-22", "opponent": "Ipswich"},
            {"id": "s20", "x": 91, "y": 50, "xg": 0.76, "result": "Goal", "minute": 71, "situation": "OpenPlay", "shot_type": "RightFoot", "date": "2025-03-01", "opponent": "Southampton"},
        ]
    }
}


def _get_default_shots(team_id: str) -> dict:
    """Generate generic shot data for any team not in mock data."""
    import random
    random.seed(hash(team_id))
    shots = []
    results = ["Goal", "SavedShot", "MissedShots", "BlockedShot"]
    situations = ["OpenPlay", "SetPiece", "FromCorner", "DirectFreekick"]
    types = ["RightFoot", "LeftFoot", "Head"]
    
    for i in range(15):
        x = random.uniform(55, 95)
        y = random.uniform(25, 75)
        xg = random.uniform(0.03, 0.75)
        result = "Goal" if xg > 0.5 and random.random() > 0.4 else random.choice(results[1:])
        shots.append({
            "id": f"s{i}", "x": round(x, 1), "y": round(y, 1), "xg": round(xg, 3),
            "result": result, "minute": random.randint(1, 90),
            "situation": random.choice(situations), "shot_type": random.choice(types),
            "date": f"2024-{random.randint(9,12):02d}-{random.randint(1,28):02d}",
            "opponent": "Unknown"
        })
    
    goals = sum(1 for s in shots if s["result"] == "Goal")
    total_xg = sum(s["xg"] for s in shots)
    return {
        "team": team_id, "season": "2024/25",
        "summary": {
            "total_shots": len(shots), "total_xg": round(total_xg, 2),
            "goals": goals, "shots_on_target": int(len(shots) * 0.4),
            "avg_xg_per_shot": round(total_xg / len(shots), 3),
            "from_open_play_pct": 0.7, "from_set_pieces_pct": 0.3
        },
        "shots": shots
    }


@router.get("/{team_id}/shots")
def get_team_shots(team_id: str, season: str = "2024/25", filter: Optional[str] = None):
    data = MOCK_SHOTS.get(team_id, _get_default_shots(team_id))
    
    if filter and filter != "all":
        shots = data["shots"]
        if filter == "goals":
            shots = [s for s in shots if s["result"] == "Goal"]
        elif filter == "open_play":
            shots = [s for s in shots if s["situation"] == "OpenPlay"]
        elif filter == "set_pieces":
            shots = [s for s in shots if s["situation"] in ["SetPiece", "FromCorner", "DirectFreekick"]]
        elif filter == "left_foot":
            shots = [s for s in shots if s["shot_type"] == "LeftFoot"]
        elif filter == "right_foot":
            shots = [s for s in shots if s["shot_type"] == "RightFoot"]
        elif filter == "headers":
            shots = [s for s in shots if s["shot_type"] == "Head"]
        return {**data, "shots": shots}
    
    return data
