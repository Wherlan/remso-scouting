"""
REMSO Scouting — Seed realistic mock data for development/demo.
Run once: python seed_data.py
"""
import sys
import os
import json
import random
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(__file__))
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from db.database import init_db, get_conn

TEAMS = [
    {"id": "arsenal", "name": "Arsenal", "slug": "arsenal", "league": "premier-league", "league_position": 2, "badge_url": "https://upload.wikimedia.org/wikipedia/en/5/53/Arsenal_FC.svg", "archetype": "POSSESSION_CONTROLLER", "drift_status": "stable"},
    {"id": "liverpool", "name": "Liverpool", "slug": "liverpool", "league": "premier-league", "league_position": 1, "badge_url": "https://upload.wikimedia.org/wikipedia/en/0/0c/Liverpool_FC.svg", "archetype": "GEGENPRESSER", "drift_status": "stable"},
    {"id": "man-city", "name": "Manchester City", "slug": "man-city", "league": "premier-league", "league_position": 4, "badge_url": "https://upload.wikimedia.org/wikipedia/en/e/eb/Manchester_City_FC_badge.svg", "archetype": "POSSESSION_CONTROLLER", "drift_status": "drifting"},
    {"id": "chelsea", "name": "Chelsea", "slug": "chelsea", "league": "premier-league", "league_position": 6, "badge_url": "https://upload.wikimedia.org/wikipedia/en/c/cc/Chelsea_FC.svg", "archetype": "HYBRID_ADAPTIVE", "drift_status": "drifting"},
    {"id": "tottenham", "name": "Tottenham", "slug": "tottenham", "league": "premier-league", "league_position": 5, "badge_url": "https://upload.wikimedia.org/wikipedia/en/b/b4/Tottenham_Hotspur.svg", "archetype": "DIRECT_COUNTER", "drift_status": "stable"},
    {"id": "man-utd", "name": "Manchester United", "slug": "man-utd", "league": "premier-league", "league_position": 14, "badge_url": "https://upload.wikimedia.org/wikipedia/en/7/7a/Manchester_United_FC_crest.svg", "archetype": "LOW_BLOCK_DEFENSIVE", "drift_status": "drifting"},
    {"id": "newcastle", "name": "Newcastle United", "slug": "newcastle", "league": "premier-league", "league_position": 7, "badge_url": "https://upload.wikimedia.org/wikipedia/en/5/56/Newcastle_United_Logo.svg", "archetype": "GEGENPRESSER", "drift_status": "stable"},
    {"id": "aston-villa", "name": "Aston Villa", "slug": "aston-villa", "league": "premier-league", "league_position": 8, "badge_url": "https://upload.wikimedia.org/wikipedia/en/9/9f/Aston_Villa_FC_crest_%282016%29.svg", "archetype": "GEGENPRESSER", "drift_status": "stable"},
    {"id": "west-ham", "name": "West Ham United", "slug": "west-ham", "league": "premier-league", "league_position": 12, "badge_url": "https://upload.wikimedia.org/wikipedia/en/c/c2/West_Ham_United_FC_logo.svg", "archetype": "WIDE_AND_DIRECT", "drift_status": "stable"},
    {"id": "brighton", "name": "Brighton & Hove Albion", "slug": "brighton", "league": "premier-league", "league_position": 9, "badge_url": "https://upload.wikimedia.org/wikipedia/en/f/fd/Brighton_%26_Hove_Albion_logo.svg", "archetype": "POSSESSION_CONTROLLER", "drift_status": "stable"},
    {"id": "wolves", "name": "Wolverhampton Wanderers", "slug": "wolves", "league": "premier-league", "league_position": 15, "badge_url": "https://upload.wikimedia.org/wikipedia/en/f/fc/Wolverhampton_Wanderers.svg", "archetype": "WIDE_AND_DIRECT", "drift_status": "stable"},
    {"id": "everton", "name": "Everton", "slug": "everton", "league": "premier-league", "league_position": 16, "badge_url": "https://upload.wikimedia.org/wikipedia/en/7/7c/Everton_FC_logo.svg", "archetype": "LOW_BLOCK_DEFENSIVE", "drift_status": "stable"},
    {"id": "crystal-palace", "name": "Crystal Palace", "slug": "crystal-palace", "league": "premier-league", "league_position": 17, "badge_url": "https://upload.wikimedia.org/wikipedia/en/a/a2/Crystal_Palace_FC_logo_%282022%29.svg", "archetype": "LOW_BLOCK_DEFENSIVE", "drift_status": "stable"},
    {"id": "brentford", "name": "Brentford", "slug": "brentford", "league": "premier-league", "league_position": 13, "badge_url": "https://upload.wikimedia.org/wikipedia/en/2/2a/Brentford_FC_crest.svg", "archetype": "DIRECT_COUNTER", "drift_status": "stable"},
    {"id": "fulham", "name": "Fulham", "slug": "fulham", "league": "premier-league", "league_position": 10, "badge_url": "https://upload.wikimedia.org/wikipedia/en/e/eb/Fulham_FC_%28shield%29.svg", "archetype": "DIRECT_COUNTER", "drift_status": "stable"},
    {"id": "bournemouth", "name": "Bournemouth", "slug": "bournemouth", "league": "premier-league", "league_position": 11, "badge_url": "https://upload.wikimedia.org/wikipedia/en/e/e5/AFC_Bournemouth_%282013%29.svg", "archetype": "GEGENPRESSER", "drift_status": "stable"},
    {"id": "nottm-forest", "name": "Nottingham Forest", "slug": "nottm-forest", "league": "premier-league", "league_position": 3, "badge_url": "https://upload.wikimedia.org/wikipedia/en/e/e5/Nottingham_Forest_F.C._logo.svg", "archetype": "LOW_BLOCK_DEFENSIVE", "drift_status": "stable"},
    {"id": "leicester", "name": "Leicester City", "slug": "leicester", "league": "premier-league", "league_position": 18, "badge_url": "https://upload.wikimedia.org/wikipedia/en/2/2d/Leicester_City_crest.svg", "archetype": "DIRECT_COUNTER", "drift_status": "stable"},
    {"id": "ipswich", "name": "Ipswich Town", "slug": "ipswich", "league": "premier-league", "league_position": 19, "badge_url": "https://upload.wikimedia.org/wikipedia/en/4/43/Ipswich_Town.svg", "archetype": "LOW_BLOCK_DEFENSIVE", "drift_status": "drifting"},
    {"id": "southampton", "name": "Southampton", "slug": "southampton", "league": "premier-league", "league_position": 20, "badge_url": "https://upload.wikimedia.org/wikipedia/en/c/c9/FC_Southampton.svg", "archetype": "LOW_BLOCK_DEFENSIVE", "drift_status": "stable"},
]

DNA_BY_ARCHETYPE = {
    "GEGENPRESSER": {"press_intensity": 82, "press_height": 78, "possession_dominance": 44, "directness": 38, "width_of_attack": 55, "transition_speed": 76, "defensive_line_height": 68, "set_piece_reliance": 30},
    "POSSESSION_CONTROLLER": {"press_intensity": 65, "press_height": 72, "possession_dominance": 68, "directness": 28, "width_of_attack": 48, "transition_speed": 52, "defensive_line_height": 72, "set_piece_reliance": 28},
    "DIRECT_COUNTER": {"press_intensity": 38, "press_height": 35, "possession_dominance": 34, "directness": 74, "width_of_attack": 52, "transition_speed": 78, "defensive_line_height": 32, "set_piece_reliance": 42},
    "LOW_BLOCK_DEFENSIVE": {"press_intensity": 30, "press_height": 28, "possession_dominance": 36, "directness": 62, "width_of_attack": 45, "transition_speed": 48, "defensive_line_height": 25, "set_piece_reliance": 68},
    "WIDE_AND_DIRECT": {"press_intensity": 52, "press_height": 48, "possession_dominance": 38, "directness": 68, "width_of_attack": 82, "transition_speed": 58, "defensive_line_height": 45, "set_piece_reliance": 62},
    "HYBRID_ADAPTIVE": {"press_intensity": 55, "press_height": 55, "possession_dominance": 55, "directness": 55, "width_of_attack": 55, "transition_speed": 55, "defensive_line_height": 55, "set_piece_reliance": 45},
}

MANAGERS = {
    "arsenal": [
        {"manager_name": "Arsène Wenger", "nationality": "🇫🇷", "start_date": "2010-08-14", "end_date": "2018-05-13", "games_managed": 320, "win_rate": 0.58, "goals_per_game": 1.8, "goals_conceded_per_game": 1.1, "archetype": "POSSESSION_CONTROLLER"},
        {"manager_name": "Unai Emery", "nationality": "🇪🇸", "start_date": "2018-05-23", "end_date": "2019-11-29", "games_managed": 78, "win_rate": 0.55, "goals_per_game": 1.9, "goals_conceded_per_game": 1.3, "archetype": "GEGENPRESSER"},
        {"manager_name": "Freddie Ljungberg", "nationality": "🇸🇪", "start_date": "2019-11-29", "end_date": "2019-12-26", "games_managed": 8, "win_rate": 0.25, "goals_per_game": 1.2, "goals_conceded_per_game": 1.5, "archetype": "HYBRID_ADAPTIVE"},
        {"manager_name": "Mikel Arteta", "nationality": "🇪🇸", "start_date": "2019-12-26", "end_date": None, "games_managed": 224, "win_rate": 0.64, "goals_per_game": 2.1, "goals_conceded_per_game": 0.9, "archetype": "POSSESSION_CONTROLLER"},
    ],
    "liverpool": [
        {"manager_name": "Brendan Rodgers", "nationality": "🇬🇧", "start_date": "2012-06-01", "end_date": "2015-10-04", "games_managed": 166, "win_rate": 0.59, "goals_per_game": 1.9, "goals_conceded_per_game": 1.1, "archetype": "POSSESSION_CONTROLLER"},
        {"manager_name": "Jürgen Klopp", "nationality": "🇩🇪", "start_date": "2015-10-08", "end_date": "2024-05-19", "games_managed": 491, "win_rate": 0.65, "goals_per_game": 2.2, "goals_conceded_per_game": 0.9, "archetype": "GEGENPRESSER"},
        {"manager_name": "Arne Slot", "nationality": "🇳🇱", "start_date": "2024-06-01", "end_date": None, "games_managed": 38, "win_rate": 0.71, "goals_per_game": 2.4, "goals_conceded_per_game": 0.8, "archetype": "GEGENPRESSER"},
    ],
    "chelsea": [
        {"manager_name": "Thomas Tuchel", "nationality": "🇩🇪", "start_date": "2021-01-26", "end_date": "2022-09-07", "games_managed": 100, "win_rate": 0.62, "goals_per_game": 1.8, "goals_conceded_per_game": 0.8, "archetype": "DIRECT_COUNTER"},
        {"manager_name": "Graham Potter", "nationality": "🇬🇧", "start_date": "2022-09-08", "end_date": "2023-04-02", "games_managed": 31, "win_rate": 0.45, "goals_per_game": 1.4, "goals_conceded_per_game": 1.2, "archetype": "POSSESSION_CONTROLLER"},
        {"manager_name": "Mauricio Pochettino", "nationality": "🇦🇷", "start_date": "2023-07-01", "end_date": "2024-05-21", "games_managed": 48, "win_rate": 0.48, "goals_per_game": 1.7, "goals_conceded_per_game": 1.3, "archetype": "GEGENPRESSER"},
        {"manager_name": "Enzo Maresca", "nationality": "🇮🇹", "start_date": "2024-06-01", "end_date": None, "games_managed": 38, "win_rate": 0.55, "goals_per_game": 1.9, "goals_conceded_per_game": 1.1, "archetype": "POSSESSION_CONTROLLER"},
    ],
}

SHOT_DATA = {
    "arsenal": {
        "summary": {"total_shots": 412, "total_xg": 58.4, "goals": 62, "shots_on_target": 168, "avg_xg_per_shot": 0.142, "from_open_play_pct": 0.71, "from_set_pieces_pct": 0.29},
        "shots": [
            {"x": 78, "y": 48, "xg": 0.31, "result": "Goal", "minute": 22, "situation": "OpenPlay", "shot_type": "RightFoot", "date": "2024-09-21"},
            {"x": 55, "y": 39, "xg": 0.08, "result": "SavedShot", "minute": 67, "situation": "OpenPlay", "shot_type": "LeftFoot", "date": "2024-10-05"},
            {"x": 88, "y": 52, "xg": 0.62, "result": "Goal", "minute": 34, "situation": "SetPiece", "shot_type": "Head", "date": "2024-10-19"},
            {"x": 72, "y": 45, "xg": 0.18, "result": "MissedShots", "minute": 14, "situation": "OpenPlay", "shot_type": "RightFoot", "date": "2024-11-02"},
            {"x": 82, "y": 50, "xg": 0.45, "result": "Goal", "minute": 56, "situation": "OpenPlay", "shot_type": "LeftFoot", "date": "2024-11-09"},
            {"x": 60, "y": 30, "xg": 0.05, "result": "BlockedShot", "minute": 72, "situation": "OpenPlay", "shot_type": "RightFoot", "date": "2024-11-09"},
            {"x": 90, "y": 47, "xg": 0.72, "result": "Goal", "minute": 89, "situation": "OpenPlay", "shot_type": "RightFoot", "date": "2024-11-23"},
            {"x": 75, "y": 55, "xg": 0.22, "result": "SavedShot", "minute": 38, "situation": "OpenPlay", "shot_type": "Head", "date": "2024-12-01"},
            {"x": 65, "y": 40, "xg": 0.09, "result": "MissedShots", "minute": 44, "situation": "OpenPlay", "shot_type": "LeftFoot", "date": "2024-12-07"},
            {"x": 85, "y": 53, "xg": 0.55, "result": "Goal", "minute": 18, "situation": "SetPiece", "shot_type": "Head", "date": "2024-12-14"},
            {"x": 77, "y": 43, "xg": 0.25, "result": "SavedShot", "minute": 63, "situation": "OpenPlay", "shot_type": "RightFoot", "date": "2024-12-21"},
            {"x": 93, "y": 48, "xg": 0.81, "result": "Goal", "minute": 7, "situation": "OpenPlay", "shot_type": "RightFoot", "date": "2025-01-04"},
            {"x": 58, "y": 60, "xg": 0.04, "result": "MissedShots", "minute": 52, "situation": "OpenPlay", "shot_type": "LeftFoot", "date": "2025-01-11"},
            {"x": 80, "y": 46, "xg": 0.38, "result": "Goal", "minute": 77, "situation": "OpenPlay", "shot_type": "RightFoot", "date": "2025-01-18"},
            {"x": 70, "y": 35, "xg": 0.12, "result": "BlockedShot", "minute": 31, "situation": "OpenPlay", "shot_type": "RightFoot", "date": "2025-01-25"},
        ]
    }
}

PLAYER_DATA = {
    "arsenal": {
        "match_id": "14566764",
        "players": [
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
        ],
        "selected_player_heatmap": {
            "player": "Bukayo Saka",
            "touches": [
                {"x": 68, "y": 71, "type": "Pass", "minute": 12},
                {"x": 74, "y": 76, "type": "TakeOn", "minute": 23},
                {"x": 81, "y": 69, "type": "BallTouch", "minute": 35},
                {"x": 72, "y": 80, "type": "Pass", "minute": 41},
                {"x": 78, "y": 74, "type": "BallTouch", "minute": 52},
                {"x": 85, "y": 72, "type": "TakeOn", "minute": 61},
                {"x": 70, "y": 68, "type": "Pass", "minute": 67},
                {"x": 76, "y": 78, "type": "BallTouch", "minute": 73},
                {"x": 82, "y": 75, "type": "Pass", "minute": 78},
                {"x": 88, "y": 71, "type": "TakeOn", "minute": 84},
            ],
            "territory_label": "Spends 71% of his time in the right wing and right half-space"
        }
    }
}


def generate_gameweek_vectors(team_id: str, archetype: str, num_gameweeks: int = 30):
    base = DNA_BY_ARCHETYPE[archetype].copy()
    managers_list = MANAGERS.get(team_id, [])
    
    vectors = []
    start_date = datetime(2024, 8, 17)
    
    for gw in range(1, num_gameweeks + 1):
        match_date = start_date + timedelta(weeks=gw - 1)
        noise = {k: v + random.uniform(-8, 8) for k, v in base.items()}
        noise = {k: max(10, min(95, v)) for k, v in noise.items()}
        
        # Determine manager
        manager = managers_list[-1]["manager_name"] if managers_list else "Unknown"
        for m in managers_list:
            m_start = datetime.strptime(m["start_date"], "%Y-%m-%d")
            m_end = datetime.strptime(m["end_date"], "%Y-%m-%d") if m["end_date"] else datetime(2099, 1, 1)
            if m_start <= match_date <= m_end:
                manager = m["manager_name"]
                break
        
        result_rand = random.random()
        goals_for = random.randint(0, 4)
        goals_against = random.randint(0, 3)
        result = "W" if goals_for > goals_against else ("D" if goals_for == goals_against else "L")
        
        vectors.append({
            "gameweek": gw,
            "match_date": match_date.strftime("%Y-%m-%d"),
            "manager_name": manager,
            "goals_for": goals_for,
            "goals_against": goals_against,
            "result": result,
            **noise
        })
    
    return vectors


def seed():
    print("Initialising database...")
    init_db()
    
    conn = get_conn()
    
    print("Seeding teams...")
    for team in TEAMS:
        conn.execute("""
            INSERT OR REPLACE INTO teams (id, name, slug, league, league_position, badge_url, archetype, drift_status, last_updated)
            VALUES (:id, :name, :slug, :league, :league_position, :badge_url, :archetype, :drift_status, :last_updated)
        """, {**team, "last_updated": datetime.utcnow().isoformat()})
    
    print("Seeding team DNA...")
    for team in TEAMS:
        dna = DNA_BY_ARCHETYPE[team["archetype"]].copy()
        # Add some team-specific variation
        dna = {k: max(10, min(95, v + random.uniform(-5, 5))) for k, v in dna.items()}
        conn.execute("""
            INSERT OR REPLACE INTO team_dna 
            (team_id, press_intensity, press_height, possession_dominance, directness,
             width_of_attack, transition_speed, defensive_line_height, set_piece_reliance, season, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            team["id"],
            dna["press_intensity"], dna["press_height"], dna["possession_dominance"],
            dna["directness"], dna["width_of_attack"], dna["transition_speed"],
            dna["defensive_line_height"], dna["set_piece_reliance"],
            "2024/25", datetime.utcnow().isoformat()
        ))
    
    print("Seeding gameweek vectors...")
    conn.execute("DELETE FROM gameweek_vectors")
    for team in TEAMS:
        vectors = generate_gameweek_vectors(team["id"], team["archetype"])
        for v in vectors:
            conn.execute("""
                INSERT INTO gameweek_vectors
                (team_id, gameweek, match_date, press_intensity, press_height, possession_dominance,
                 directness, width_of_attack, transition_speed, defensive_line_height, set_piece_reliance,
                 goals_for, goals_against, result, manager_name)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                team["id"], v["gameweek"], v["match_date"],
                v["press_intensity"], v["press_height"], v["possession_dominance"],
                v["directness"], v["width_of_attack"], v["transition_speed"],
                v["defensive_line_height"], v["set_piece_reliance"],
                v["goals_for"], v["goals_against"], v["result"], v["manager_name"]
            ))
    
    print("Seeding manager eras...")
    conn.execute("DELETE FROM manager_eras")
    for team_id, eras in MANAGERS.items():
        prev_dna = None
        for i, era in enumerate(eras):
            dna = DNA_BY_ARCHETYPE[era["archetype"]].copy()
            dna = {k: max(10, min(95, v + random.uniform(-3, 3))) for k, v in dna.items()}
            
            delta = None
            if prev_dna:
                delta = {k: round(dna[k] - prev_dna[k], 1) for k in dna}
                changes = sorted(delta.items(), key=lambda x: abs(x[1]), reverse=True)[:3]
                delta["top_changes"] = [[k, v] for k, v in changes]
            
            conn.execute("""
                INSERT INTO manager_eras
                (team_id, manager_name, nationality, start_date, end_date, games_managed,
                 win_rate, goals_per_game, goals_conceded_per_game, archetype, era_dna, delta_vs_previous)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                team_id, era["manager_name"], era["nationality"],
                era["start_date"], era.get("end_date"),
                era["games_managed"], era["win_rate"], era["goals_per_game"],
                era["goals_conceded_per_game"], era["archetype"],
                json.dumps(dna), json.dumps(delta) if delta else None
            ))
            prev_dna = dna
    
    print("Seeding historical clashes...")
    conn.execute("DELETE FROM historical_clashes")
    archetype_ids = list(DNA_BY_ARCHETYPE.keys())
    team_names = [t["name"] for t in TEAMS]
    competitions = ["Premier League", "FA Cup", "Champions League", "EFL Cup"]
    
    for _ in range(200):
        a = random.choice(archetype_ids)
        b = random.choice(archetype_ids)
        ta = random.choice(team_names)
        tb = random.choice([n for n in team_names if n != ta])
        score_a = random.randint(0, 5)
        score_b = random.randint(0, 5)
        winner = ta if score_a > score_b else (tb if score_b > score_a else "Draw")
        days_ago = random.randint(0, 1825)
        match_date = (datetime.utcnow() - timedelta(days=days_ago)).strftime("%Y-%m-%d")
        
        conn.execute("""
            INSERT INTO historical_clashes
            (archetype_a, archetype_b, team_a, team_b, date, competition,
             score_a, score_b, winner, goals_total, style_clash_rating)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            a, b, ta, tb, match_date, random.choice(competitions),
            score_a, score_b, winner, score_a + score_b,
            round(random.uniform(1, 10), 1)
        ))
    
    print("Seeding upcoming fixtures...")
    conn.execute("DELETE FROM fixtures")
    future_date = datetime.utcnow() + timedelta(days=3)
    for i in range(0, len(TEAMS) - 1, 2):
        conn.execute("""
            INSERT INTO fixtures (home_team_id, away_team_id, match_date, competition, status)
            VALUES (?, ?, ?, ?, ?)
        """, (
            TEAMS[i]["id"], TEAMS[i+1]["id"],
            (future_date + timedelta(days=i)).strftime("%Y-%m-%d"),
            "Premier League", "upcoming"
        ))
    
    conn.commit()
    conn.close()
    print("✅ Seed complete!")


if __name__ == "__main__":
    seed()
