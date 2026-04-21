"""REMSO Scouting — Player heatmap router."""
from fastapi import APIRouter
import random

router = APIRouter()

ARSENAL_PLAYERS = [
    {"name": "David Raya", "position": "GK", "shirt": 22, "avg_x": 12, "avg_y": 50, "rating": 7.2, "total_touches": 38},
    {"name": "Ben White", "position": "RB", "shirt": 4, "avg_x": 35, "avg_y": 78, "rating": 7.5, "total_touches": 62},
    {"name": "William Saliba", "position": "CB", "shirt": 12, "avg_x": 28, "avg_y": 60, "rating": 7.8, "total_touches": 71},
    {"name": "Gabriel Magalhães", "position": "CB", "shirt": 6, "avg_x": 28, "avg_y": 38, "rating": 7.4, "total_touches": 68},
    {"name": "Oleksandr Zinchenko", "position": "LB", "shirt": 35, "avg_x": 45, "avg_y": 22, "rating": 7.1, "total_touches": 58},
    {"name": "Thomas Partey", "position": "DM", "shirt": 5, "avg_x": 48, "avg_y": 52, "rating": 7.3, "total_touches": 74},
    {"name": "Martin Ødegaard", "position": "CAM", "shirt": 8, "avg_x": 62, "avg_y": 55, "rating": 8.1, "total_touches": 88},
    {"name": "Declan Rice", "position": "CM", "shirt": 41, "avg_x": 52, "avg_y": 44, "rating": 7.9, "total_touches": 81},
    {"name": "Bukayo Saka", "position": "RW", "shirt": 7, "avg_x": 68, "avg_y": 76, "rating": 8.4, "total_touches": 72},
    {"name": "Leandro Trossard", "position": "LW", "shirt": 19, "avg_x": 65, "avg_y": 28, "rating": 7.6, "total_touches": 64},
    {"name": "Kai Havertz", "position": "ST", "shirt": 29, "avg_x": 75, "avg_y": 50, "rating": 7.2, "total_touches": 48},
]

def gen_generic_players(team_id: str):
    random.seed(hash(team_id))
    positions = [
        ("GK", 1, 12, 50), ("RB", 2, 35, 75), ("CB", 3, 28, 62), ("CB", 4, 28, 38),
        ("LB", 5, 35, 25), ("CM", 6, 48, 65), ("CM", 7, 52, 50), ("CM", 8, 48, 35),
        ("RW", 9, 65, 72), ("ST", 10, 72, 50), ("LW", 11, 65, 28),
    ]
    return [{"name": f"Player {i+1}", "position": p, "shirt": i+1, "avg_x": x, "avg_y": y,
             "rating": round(random.uniform(6.5, 8.5), 1), "total_touches": random.randint(40, 90)}
            for i, (p, _, x, y) in enumerate(positions)]


@router.get("/{match_id}/positions")
def get_positions(match_id: str, team: str = "arsenal"):
    players = ARSENAL_PLAYERS if team == "arsenal" else gen_generic_players(team)
    heatmap = {
        "player": "Bukayo Saka" if team == "arsenal" else "Player 9",
        "touches": [{"x": 68+i*2, "y": 71+i, "type": "Pass", "minute": 10+i*7} for i in range(10)],
        "territory_label": "Spends most time in the right wing and right half-space",
        "total_touches": 72
    }
    return {"match_id": match_id, "team": team, "players": players, "selected_player_heatmap": heatmap}


@router.get("/{match_id}/heatmap/{player_name}")
def get_player_heatmap(match_id: str, player_name: str):
    import math
    # Find player from arsenal data or generate
    player = next((p for p in ARSENAL_PLAYERS if p["name"].lower() == player_name.lower()), None)
    if not player:
        player = {"name": player_name, "avg_x": 60, "avg_y": 50, "total_touches": 60}
    
    cx, cy = player["avg_x"], player["avg_y"]
    touches = []
    for i in range(25):
        angle = i * (2 * math.pi / 25)
        spread = 15
        x = cx + math.cos(angle) * spread * random.uniform(0.2, 1)
        y = cy + math.sin(angle) * spread * random.uniform(0.2, 1)
        touches.append({"x": round(min(95, max(5, x)), 1), "y": round(min(95, max(5, y)), 1),
                         "type": random.choice(["Pass", "TakeOn", "BallTouch"]), "minute": random.randint(1, 90)})
    
    return {"player": player_name, "touches": touches,
            "territory_label": f"Concentrated in the {'right' if cy > 50 else 'left'} half of the pitch",
            "total_touches": player["total_touches"]}
