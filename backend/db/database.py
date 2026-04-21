"""
REMSO Scouting — Database layer
Supports Postgres (production, set DATABASE_URL) and SQLite (local dev fallback).
"""
import os
import json
from datetime import datetime, timedelta
from typing import Optional, List, Dict

DATABASE_URL = os.environ.get("DATABASE_URL", "")
USE_POSTGRES = bool(DATABASE_URL)

if USE_POSTGRES:
    import psycopg2
    import psycopg2.extras
    def get_conn():
        conn = psycopg2.connect(DATABASE_URL, cursor_factory=psycopg2.extras.RealDictCursor)
        return conn
else:
    import sqlite3
    SQLITE_PATH = os.environ.get("REMSO_DB_PATH", "remso.db")
    def get_conn():
        conn = sqlite3.connect(SQLITE_PATH, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn


def _rows(sql: str, params=()):
    if not USE_POSTGRES:
        sql = sql.replace("%s", "?")
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        rows = cur.fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def _row(sql: str, params=()):
    if not USE_POSTGRES:
        sql = sql.replace("%s", "?")
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        r = cur.fetchone()
        return dict(r) if r else None
    finally:
        conn.close()


def _run(sql: str, params=(), many=False, many_params=None):
    if not USE_POSTGRES:
        sql = sql.replace("%s", "?")
    conn = get_conn()
    try:
        cur = conn.cursor()
        if many and many_params:
            cur.executemany(sql, many_params)
        else:
            cur.execute(sql, params)
        conn.commit()
    finally:
        conn.close()


# ── Schema ─────────────────────────────────────────────────────────────────────

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    pg = USE_POSTGRES
    ai = "SERIAL PRIMARY KEY" if pg else "INTEGER PRIMARY KEY AUTOINCREMENT"

    cur.execute("""CREATE TABLE IF NOT EXISTS teams (
        id TEXT PRIMARY KEY, name TEXT NOT NULL, slug TEXT UNIQUE NOT NULL,
        league TEXT, league_position INTEGER, badge_url TEXT,
        archetype TEXT, drift_status TEXT DEFAULT 'stable', last_updated TEXT)""")

    cur.execute("""CREATE TABLE IF NOT EXISTS team_dna (
        team_id TEXT PRIMARY KEY, press_intensity REAL DEFAULT 50,
        press_height REAL DEFAULT 50, possession_dominance REAL DEFAULT 50,
        directness REAL DEFAULT 50, width_of_attack REAL DEFAULT 50,
        transition_speed REAL DEFAULT 50, defensive_line_height REAL DEFAULT 50,
        set_piece_reliance REAL DEFAULT 50, season TEXT, updated_at TEXT)""")

    cur.execute(f"""CREATE TABLE IF NOT EXISTS gameweek_vectors (
        id {ai}, team_id TEXT NOT NULL, gameweek INTEGER, match_date TEXT,
        press_intensity REAL, press_height REAL, possession_dominance REAL,
        directness REAL, width_of_attack REAL, transition_speed REAL,
        defensive_line_height REAL, set_piece_reliance REAL,
        goals_for INTEGER DEFAULT 0, goals_against INTEGER DEFAULT 0,
        result TEXT, manager_name TEXT)""")

    cur.execute(f"""CREATE TABLE IF NOT EXISTS manager_eras (
        id {ai}, team_id TEXT NOT NULL, manager_name TEXT NOT NULL,
        nationality TEXT, start_date TEXT, end_date TEXT,
        games_managed INTEGER DEFAULT 0, win_rate REAL,
        goals_per_game REAL, goals_conceded_per_game REAL,
        archetype TEXT, era_dna TEXT, delta_vs_previous TEXT)""")

    cur.execute(f"""CREATE TABLE IF NOT EXISTS historical_clashes (
        id {ai}, archetype_a TEXT NOT NULL, archetype_b TEXT NOT NULL,
        team_a TEXT, team_b TEXT, match_date TEXT, competition TEXT,
        score_a INTEGER, score_b INTEGER, winner TEXT,
        goals_total INTEGER, style_clash_rating REAL, match_url TEXT)""")

    cur.execute(f"""CREATE TABLE IF NOT EXISTS fixtures (
        id {ai}, home_team_id TEXT, away_team_id TEXT,
        match_date TEXT, competition TEXT, match_id TEXT,
        status TEXT DEFAULT 'upcoming')""")

    cur.execute("""CREATE TABLE IF NOT EXISTS scrape_cache (
        cache_key TEXT PRIMARY KEY, data TEXT, cached_at TEXT, expires_at TEXT)""")

    cur.execute(f"""CREATE TABLE IF NOT EXISTS scrape_log (
        id {ai}, team_id TEXT, source TEXT, status TEXT, message TEXT, ran_at TEXT)""")

    conn.commit()
    conn.close()


# ── Upserts ────────────────────────────────────────────────────────────────────

def upsert_team(team: Dict):
    if USE_POSTGRES:
        _run("""
            INSERT INTO teams (id,name,slug,league,league_position,badge_url,archetype,drift_status,last_updated)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT (id) DO UPDATE SET name=EXCLUDED.name,slug=EXCLUDED.slug,
            league=EXCLUDED.league,league_position=EXCLUDED.league_position,
            badge_url=EXCLUDED.badge_url,archetype=EXCLUDED.archetype,
            drift_status=EXCLUDED.drift_status,last_updated=EXCLUDED.last_updated""",
            (team['id'],team['name'],team['slug'],team.get('league'),team.get('league_position'),
             team.get('badge_url'),team.get('archetype'),team.get('drift_status','stable'),
             team.get('last_updated',datetime.utcnow().isoformat())))
    else:
        _run("""INSERT OR REPLACE INTO teams
            (id,name,slug,league,league_position,badge_url,archetype,drift_status,last_updated)
            VALUES (?,?,?,?,?,?,?,?,?)""",
            (team['id'],team['name'],team['slug'],team.get('league'),team.get('league_position'),
             team.get('badge_url'),team.get('archetype'),team.get('drift_status','stable'),
             team.get('last_updated',datetime.utcnow().isoformat())))


def upsert_team_dna(team_id: str, dna: Dict, season: str = "2024/25"):
    now = datetime.utcnow().isoformat()
    vals = (team_id, dna.get('press_intensity',50), dna.get('press_height',50),
            dna.get('possession_dominance',50), dna.get('directness',50),
            dna.get('width_of_attack',50), dna.get('transition_speed',50),
            dna.get('defensive_line_height',50), dna.get('set_piece_reliance',50), season, now)
    if USE_POSTGRES:
        _run("""INSERT INTO team_dna
            (team_id,press_intensity,press_height,possession_dominance,directness,
             width_of_attack,transition_speed,defensive_line_height,set_piece_reliance,season,updated_at)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT (team_id) DO UPDATE SET
            press_intensity=EXCLUDED.press_intensity,press_height=EXCLUDED.press_height,
            possession_dominance=EXCLUDED.possession_dominance,directness=EXCLUDED.directness,
            width_of_attack=EXCLUDED.width_of_attack,transition_speed=EXCLUDED.transition_speed,
            defensive_line_height=EXCLUDED.defensive_line_height,
            set_piece_reliance=EXCLUDED.set_piece_reliance,
            season=EXCLUDED.season,updated_at=EXCLUDED.updated_at""", vals)
    else:
        _run("""INSERT OR REPLACE INTO team_dna
            (team_id,press_intensity,press_height,possession_dominance,directness,
             width_of_attack,transition_speed,defensive_line_height,set_piece_reliance,season,updated_at)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)""", vals)


def insert_gameweek_vector(team_id: str, v: Dict):
    vals = (team_id,v.get('gameweek'),v.get('match_date'),
            v.get('press_intensity',50),v.get('press_height',50),v.get('possession_dominance',50),
            v.get('directness',50),v.get('width_of_attack',50),v.get('transition_speed',50),
            v.get('defensive_line_height',50),v.get('set_piece_reliance',50),
            v.get('goals_for',0),v.get('goals_against',0),v.get('result',''),v.get('manager_name',''))
    sql = """INSERT INTO gameweek_vectors
        (team_id,gameweek,match_date,press_intensity,press_height,possession_dominance,
         directness,width_of_attack,transition_speed,defensive_line_height,set_piece_reliance,
         goals_for,goals_against,result,manager_name)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
    _run(sql, vals)


def insert_manager_era(team_id: str, era: Dict):
    sql = """INSERT INTO manager_eras
        (team_id,manager_name,nationality,start_date,end_date,games_managed,
         win_rate,goals_per_game,goals_conceded_per_game,archetype,era_dna,delta_vs_previous)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
    _run(sql, (team_id, era['manager_name'], era.get('nationality'), era['start_date'],
               era.get('end_date'), era.get('games_managed',0), era.get('win_rate',0),
               era.get('goals_per_game',0), era.get('goals_conceded_per_game',0),
               era.get('archetype',''), json.dumps(era.get('era_dna',{})),
               json.dumps(era.get('delta_vs_previous')) if era.get('delta_vs_previous') else None))


def insert_historical_clash(clash: Dict):
    sql = """INSERT INTO historical_clashes
        (archetype_a,archetype_b,team_a,team_b,match_date,competition,
         score_a,score_b,winner,goals_total,style_clash_rating,match_url)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
    _run(sql, (clash['archetype_a'],clash['archetype_b'],clash.get('team_a'),clash.get('team_b'),
               clash.get('match_date'),clash.get('competition'),
               clash.get('score_a',0),clash.get('score_b',0),clash.get('winner'),
               clash.get('goals_total',0),clash.get('style_clash_rating'),clash.get('match_url')))


# ── Reads ──────────────────────────────────────────────────────────────────────

def get_team(team_id: str) -> Optional[Dict]:
    return _row("SELECT * FROM teams WHERE id=%s OR slug=%s", (team_id, team_id))

def get_all_teams(league: Optional[str] = None) -> List[Dict]:
    if league:
        return _rows("SELECT * FROM teams WHERE league=%s", (league,))
    return _rows("SELECT * FROM teams")

def get_team_dna(team_id: str) -> Optional[Dict]:
    return _row("SELECT * FROM team_dna WHERE team_id=%s", (team_id,))

def get_gameweek_vectors(team_id: str, limit: int = 38) -> List[Dict]:
    return _rows("SELECT * FROM gameweek_vectors WHERE team_id=%s ORDER BY gameweek ASC LIMIT %s", (team_id, limit))

def get_manager_eras(team_id: str) -> List[Dict]:
    rows = _rows("SELECT * FROM manager_eras WHERE team_id=%s ORDER BY start_date ASC", (team_id,))
    for r in rows:
        r['era_dna'] = json.loads(r['era_dna']) if r.get('era_dna') else {}
        r['delta_vs_previous'] = json.loads(r['delta_vs_previous']) if r.get('delta_vs_previous') else None
    return rows

def get_historical_clashes(arch_a: str, arch_b: str, limit: int = 50) -> List[Dict]:
    return _rows("""SELECT * FROM historical_clashes
        WHERE (archetype_a=%s AND archetype_b=%s) OR (archetype_a=%s AND archetype_b=%s)
        ORDER BY match_date DESC LIMIT %s""", (arch_a, arch_b, arch_b, arch_a, limit))

def get_upcoming_fixtures(limit: int = 10) -> List[Dict]:
    return _rows("""SELECT f.*,
        th.name as home_name,th.slug as home_slug,th.archetype as home_archetype,
        ta.name as away_name,ta.slug as away_slug,ta.archetype as away_archetype
        FROM fixtures f
        LEFT JOIN teams th ON f.home_team_id=th.id
        LEFT JOIN teams ta ON f.away_team_id=ta.id
        WHERE f.status='upcoming' ORDER BY f.match_date ASC LIMIT %s""", (limit,))

def is_data_stale(team_id: str, max_age_days: int = 7) -> bool:
    row = _row("SELECT updated_at FROM team_dna WHERE team_id=%s", (team_id,))
    if not row or not row.get('updated_at'):
        return True
    try:
        return (datetime.utcnow() - datetime.fromisoformat(row['updated_at'])).days >= max_age_days
    except Exception:
        return True

def cache_get(key: str) -> Optional[str]:
    row = _row("SELECT data FROM scrape_cache WHERE cache_key=%s AND expires_at>%s",
               (key, datetime.utcnow().isoformat()))
    return row['data'] if row else None

def cache_set(key: str, data: str, ttl_seconds: int = 3600):
    now = datetime.utcnow()
    expires = (now + timedelta(seconds=ttl_seconds)).isoformat()
    if USE_POSTGRES:
        _run("""INSERT INTO scrape_cache (cache_key,data,cached_at,expires_at) VALUES (%s,%s,%s,%s)
            ON CONFLICT (cache_key) DO UPDATE SET data=EXCLUDED.data,
            cached_at=EXCLUDED.cached_at,expires_at=EXCLUDED.expires_at""",
            (key, data, now.isoformat(), expires))
    else:
        _run("INSERT OR REPLACE INTO scrape_cache (cache_key,data,cached_at,expires_at) VALUES (?,?,?,?)",
             (key, data, now.isoformat(), expires))

def log_scrape(team_id: str, source: str, status: str, message: str = ""):
    _run("INSERT INTO scrape_log (team_id,source,status,message,ran_at) VALUES (%s,%s,%s,%s,%s)",
         (team_id, source, status, message, datetime.utcnow().isoformat()))
