"""
REMSO Scouting — Seed 2024/25 Premier League data.
Run: python seed_data.py
Works with both SQLite (local) and Postgres (production via DATABASE_URL env var).
"""
import sys, os, json, random
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from db.database import (init_db, upsert_team, upsert_team_dna, insert_gameweek_vector,
                          insert_manager_era, insert_historical_clash, _rows, _run)

TEAMS = [
    {"id":"liverpool","name":"Liverpool","slug":"liverpool","league":"premier-league","league_position":1,"badge_url":"https://upload.wikimedia.org/wikipedia/en/0/0c/Liverpool_FC.svg","archetype":"GEGENPRESSER","drift_status":"stable"},
    {"id":"arsenal","name":"Arsenal","slug":"arsenal","league":"premier-league","league_position":2,"badge_url":"https://upload.wikimedia.org/wikipedia/en/5/53/Arsenal_FC.svg","archetype":"POSSESSION_CONTROLLER","drift_status":"stable"},
    {"id":"nottm-forest","name":"Nottingham Forest","slug":"nottm-forest","league":"premier-league","league_position":3,"badge_url":"https://upload.wikimedia.org/wikipedia/en/e/e5/Nottingham_Forest_F.C._logo.svg","archetype":"LOW_BLOCK_DEFENSIVE","drift_status":"stable"},
    {"id":"man-city","name":"Manchester City","slug":"man-city","league":"premier-league","league_position":4,"badge_url":"https://upload.wikimedia.org/wikipedia/en/e/eb/Manchester_City_FC_badge.svg","archetype":"POSSESSION_CONTROLLER","drift_status":"drifting"},
    {"id":"chelsea","name":"Chelsea","slug":"chelsea","league":"premier-league","league_position":5,"badge_url":"https://upload.wikimedia.org/wikipedia/en/c/cc/Chelsea_FC.svg","archetype":"HYBRID_ADAPTIVE","drift_status":"drifting"},
    {"id":"newcastle","name":"Newcastle United","slug":"newcastle","league":"premier-league","league_position":6,"badge_url":"https://upload.wikimedia.org/wikipedia/en/5/56/Newcastle_United_Logo.svg","archetype":"GEGENPRESSER","drift_status":"stable"},
    {"id":"aston-villa","name":"Aston Villa","slug":"aston-villa","league":"premier-league","league_position":7,"badge_url":"https://upload.wikimedia.org/wikipedia/en/9/9f/Aston_Villa_FC_crest_%282016%29.svg","archetype":"GEGENPRESSER","drift_status":"stable"},
    {"id":"brighton","name":"Brighton","slug":"brighton","league":"premier-league","league_position":8,"badge_url":"https://upload.wikimedia.org/wikipedia/en/f/fd/Brighton_%26_Hove_Albion_logo.svg","archetype":"POSSESSION_CONTROLLER","drift_status":"stable"},
    {"id":"brentford","name":"Brentford","slug":"brentford","league":"premier-league","league_position":9,"badge_url":"https://upload.wikimedia.org/wikipedia/en/2/2a/Brentford_FC_crest.svg","archetype":"DIRECT_COUNTER","drift_status":"stable"},
    {"id":"fulham","name":"Fulham","slug":"fulham","league":"premier-league","league_position":10,"badge_url":"https://upload.wikimedia.org/wikipedia/en/e/eb/Fulham_FC_%28shield%29.svg","archetype":"DIRECT_COUNTER","drift_status":"stable"},
    {"id":"bournemouth","name":"Bournemouth","slug":"bournemouth","league":"premier-league","league_position":11,"badge_url":"https://upload.wikimedia.org/wikipedia/en/e/e5/AFC_Bournemouth_%282013%29.svg","archetype":"GEGENPRESSER","drift_status":"stable"},
    {"id":"west-ham","name":"West Ham United","slug":"west-ham","league":"premier-league","league_position":12,"badge_url":"https://upload.wikimedia.org/wikipedia/en/c/c2/West_Ham_United_FC_logo.svg","archetype":"WIDE_AND_DIRECT","drift_status":"stable"},
    {"id":"man-utd","name":"Manchester United","slug":"man-utd","league":"premier-league","league_position":13,"badge_url":"https://upload.wikimedia.org/wikipedia/en/7/7a/Manchester_United_FC_crest.svg","archetype":"LOW_BLOCK_DEFENSIVE","drift_status":"drifting"},
    {"id":"tottenham","name":"Tottenham Hotspur","slug":"tottenham","league":"premier-league","league_position":17,"badge_url":"https://upload.wikimedia.org/wikipedia/en/b/b4/Tottenham_Hotspur.svg","archetype":"DIRECT_COUNTER","drift_status":"stable"},
    {"id":"wolves","name":"Wolverhampton Wanderers","slug":"wolves","league":"premier-league","league_position":14,"badge_url":"https://upload.wikimedia.org/wikipedia/en/f/fc/Wolverhampton_Wanderers.svg","archetype":"WIDE_AND_DIRECT","drift_status":"stable"},
    {"id":"everton","name":"Everton","slug":"everton","league":"premier-league","league_position":15,"badge_url":"https://upload.wikimedia.org/wikipedia/en/7/7c/Everton_FC_logo.svg","archetype":"LOW_BLOCK_DEFENSIVE","drift_status":"stable"},
    {"id":"crystal-palace","name":"Crystal Palace","slug":"crystal-palace","league":"premier-league","league_position":16,"badge_url":"https://upload.wikimedia.org/wikipedia/en/a/a2/Crystal_Palace_FC_logo_%282022%29.svg","archetype":"LOW_BLOCK_DEFENSIVE","drift_status":"stable"},
    {"id":"ipswich","name":"Ipswich Town","slug":"ipswich","league":"premier-league","league_position":19,"badge_url":"https://upload.wikimedia.org/wikipedia/en/4/43/Ipswich_Town.svg","archetype":"LOW_BLOCK_DEFENSIVE","drift_status":"stable"},
    {"id":"leicester","name":"Leicester City","slug":"leicester","league":"premier-league","league_position":18,"badge_url":"https://upload.wikimedia.org/wikipedia/en/2/2d/Leicester_City_crest.svg","archetype":"DIRECT_COUNTER","drift_status":"stable"},
    {"id":"southampton","name":"Southampton","slug":"southampton","league":"premier-league","league_position":20,"badge_url":"https://upload.wikimedia.org/wikipedia/en/c/c9/FC_Southampton.svg","archetype":"LOW_BLOCK_DEFENSIVE","drift_status":"stable"},
]

DNA = {
    "GEGENPRESSER":         {"press_intensity":82,"press_height":78,"possession_dominance":44,"directness":38,"width_of_attack":55,"transition_speed":76,"defensive_line_height":68,"set_piece_reliance":30},
    "POSSESSION_CONTROLLER":{"press_intensity":65,"press_height":72,"possession_dominance":68,"directness":28,"width_of_attack":48,"transition_speed":52,"defensive_line_height":72,"set_piece_reliance":28},
    "DIRECT_COUNTER":       {"press_intensity":38,"press_height":35,"possession_dominance":34,"directness":74,"width_of_attack":52,"transition_speed":78,"defensive_line_height":32,"set_piece_reliance":42},
    "LOW_BLOCK_DEFENSIVE":  {"press_intensity":30,"press_height":28,"possession_dominance":36,"directness":62,"width_of_attack":45,"transition_speed":48,"defensive_line_height":25,"set_piece_reliance":68},
    "WIDE_AND_DIRECT":      {"press_intensity":52,"press_height":48,"possession_dominance":38,"directness":68,"width_of_attack":82,"transition_speed":58,"defensive_line_height":45,"set_piece_reliance":62},
    "HYBRID_ADAPTIVE":      {"press_intensity":55,"press_height":55,"possession_dominance":55,"directness":55,"width_of_attack":55,"transition_speed":55,"defensive_line_height":55,"set_piece_reliance":45},
}

MANAGERS = {
    "arsenal":   [
        {"manager_name":"Arsène Wenger","nationality":"🇫🇷","start_date":"2010-08-14","end_date":"2018-05-13","games_managed":320,"win_rate":0.58,"goals_per_game":1.8,"goals_conceded_per_game":1.1,"archetype":"POSSESSION_CONTROLLER"},
        {"manager_name":"Unai Emery","nationality":"🇪🇸","start_date":"2018-05-23","end_date":"2019-11-29","games_managed":78,"win_rate":0.55,"goals_per_game":1.9,"goals_conceded_per_game":1.3,"archetype":"GEGENPRESSER"},
        {"manager_name":"Mikel Arteta","nationality":"🇪🇸","start_date":"2019-12-26","end_date":None,"games_managed":224,"win_rate":0.64,"goals_per_game":2.1,"goals_conceded_per_game":0.9,"archetype":"POSSESSION_CONTROLLER"},
    ],
    "liverpool": [
        {"manager_name":"Brendan Rodgers","nationality":"🇬🇧","start_date":"2012-06-01","end_date":"2015-10-04","games_managed":166,"win_rate":0.59,"goals_per_game":1.9,"goals_conceded_per_game":1.1,"archetype":"POSSESSION_CONTROLLER"},
        {"manager_name":"Jürgen Klopp","nationality":"🇩🇪","start_date":"2015-10-08","end_date":"2024-05-19","games_managed":491,"win_rate":0.65,"goals_per_game":2.2,"goals_conceded_per_game":0.9,"archetype":"GEGENPRESSER"},
        {"manager_name":"Arne Slot","nationality":"🇳🇱","start_date":"2024-06-01","end_date":None,"games_managed":38,"win_rate":0.71,"goals_per_game":2.4,"goals_conceded_per_game":0.8,"archetype":"GEGENPRESSER"},
    ],
    "chelsea":   [
        {"manager_name":"Thomas Tuchel","nationality":"🇩🇪","start_date":"2021-01-26","end_date":"2022-09-07","games_managed":100,"win_rate":0.62,"goals_per_game":1.8,"goals_conceded_per_game":0.8,"archetype":"DIRECT_COUNTER"},
        {"manager_name":"Mauricio Pochettino","nationality":"🇦🇷","start_date":"2023-07-01","end_date":"2024-05-21","games_managed":48,"win_rate":0.48,"goals_per_game":1.7,"goals_conceded_per_game":1.3,"archetype":"GEGENPRESSER"},
        {"manager_name":"Enzo Maresca","nationality":"🇮🇹","start_date":"2024-06-01","end_date":None,"games_managed":38,"win_rate":0.55,"goals_per_game":1.9,"goals_conceded_per_game":1.1,"archetype":"POSSESSION_CONTROLLER"},
    ],
    "man-city":  [
        {"manager_name":"Pep Guardiola","nationality":"🇪🇸","start_date":"2016-07-01","end_date":None,"games_managed":340,"win_rate":0.72,"goals_per_game":2.5,"goals_conceded_per_game":0.7,"archetype":"POSSESSION_CONTROLLER"},
    ],
}

def gen_vectors(team_id, archetype, n=30):
    base = DNA[archetype].copy()
    start = datetime(2024, 8, 17)
    mgrs = MANAGERS.get(team_id, [])
    out = []
    for gw in range(1, n+1):
        d = start + timedelta(weeks=gw-1)
        v = {k: max(10, min(95, base[k] + random.uniform(-8, 8))) for k in base}
        mgr = mgrs[-1]["manager_name"] if mgrs else "Unknown"
        for m in mgrs:
            ms = datetime.strptime(m["start_date"], "%Y-%m-%d")
            me = datetime.strptime(m["end_date"], "%Y-%m-%d") if m.get("end_date") else datetime(2099,1,1)
            if ms <= d <= me:
                mgr = m["manager_name"]; break
        gf = random.randint(0, 4); ga = random.randint(0, 3)
        out.append({**v, "gameweek":gw, "match_date":d.strftime("%Y-%m-%d"),
                    "manager_name":mgr, "goals_for":gf, "goals_against":ga,
                    "result":"W" if gf>ga else ("D" if gf==ga else "L")})
    return out

def seed():
    print("Initialising DB...")
    init_db()

    # Clear existing data
    for tbl in ["fixtures","historical_clashes","manager_eras","gameweek_vectors","team_dna","teams"]:
        try:
            _run(f"DELETE FROM {tbl}")
        except Exception:
            pass

    print("Seeding teams + DNA...")
    for t in TEAMS:
        upsert_team({**t, "last_updated": datetime.utcnow().isoformat()})
        dna = {k: max(10, min(95, v + random.uniform(-5,5))) for k,v in DNA[t["archetype"]].items()}
        upsert_team_dna(t["id"], dna)

    print("Seeding gameweek vectors...")
    for t in TEAMS:
        for v in gen_vectors(t["id"], t["archetype"]):
            insert_gameweek_vector(t["id"], v)

    print("Seeding manager eras...")
    for team_id, eras in MANAGERS.items():
        prev_dna = None
        for i, era in enumerate(eras):
            dna = {k: max(10, min(95, v + random.uniform(-3,3))) for k,v in DNA[era["archetype"]].items()}
            delta = None
            if prev_dna:
                delta = {k: round(dna[k]-prev_dna[k],1) for k in dna}
                delta["top_changes"] = [[k,v] for k,v in sorted(delta.items(), key=lambda x:abs(x[1]), reverse=True)[:3]]
            insert_manager_era(team_id, {**era, "era_dna": dna, "delta_vs_previous": delta})
            prev_dna = dna

    print("Seeding historical clashes...")
    archs = list(DNA.keys())
    tnames = [t["name"] for t in TEAMS]
    comps = ["Premier League","FA Cup","Champions League","EFL Cup"]
    for _ in range(200):
        a, b = random.choice(archs), random.choice(archs)
        ta, tb = random.choice(tnames), random.choice(tnames)
        sa, sb = random.randint(0,4), random.randint(0,3)
        insert_historical_clash({
            "archetype_a":a, "archetype_b":b, "team_a":ta, "team_b":tb,
            "match_date":(datetime.utcnow()-timedelta(days=random.randint(0,1825))).strftime("%Y-%m-%d"),
            "competition":random.choice(comps),
            "score_a":sa,"score_b":sb,
            "winner":ta if sa>sb else (tb if sb>sa else "Draw"),
            "goals_total":sa+sb,"style_clash_rating":round(random.uniform(1,10),1)
        })

    print("Seeding fixtures...")
    future = datetime.utcnow() + timedelta(days=3)
    for i in range(0, len(TEAMS)-1, 2):
        _run("INSERT INTO fixtures (home_team_id,away_team_id,match_date,competition,status) VALUES (%s,%s,%s,%s,%s)",
             (TEAMS[i]["id"], TEAMS[i+1]["id"],
              (future+timedelta(days=i)).strftime("%Y-%m-%d"), "Premier League","upcoming"))

    print("✅ Seed complete!")

if __name__ == "__main__":
    seed()
