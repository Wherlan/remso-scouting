"""
REMSO Scouting — Live data pipeline
Pulls real data from FBref and seeds it into the DB.
Called on-demand (lazy) when a team's data is stale.
Rate-limited — safe to run per request.
"""
import sys, os, json, re
from datetime import datetime
from typing import Optional

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from db.database import (upsert_team, upsert_team_dna, insert_gameweek_vector,
                          insert_historical_clash, log_scrape, cache_get, cache_set, is_data_stale)
from services.tactical_dna import classify_archetype, average_dna
from services.archetype_config import ARCHETYPES

# FBref league URLs — extend this dict to support more leagues
LEAGUE_FBREF_URLS = {
    "premier-league": "https://fbref.com/en/comps/9/Premier-League-Stats",
    "la-liga":        "https://fbref.com/en/comps/12/La-Liga-Stats",
    "bundesliga":     "https://fbref.com/en/comps/20/Bundesliga-Stats",
    "serie-a":        "https://fbref.com/en/comps/11/Serie-A-Stats",
    "ligue-1":        "https://fbref.com/en/comps/13/Ligue-1-Stats",
}

DNA_KEYS = [
    "press_intensity", "press_height", "possession_dominance", "directness",
    "width_of_attack", "transition_speed", "defensive_line_height", "set_piece_reliance"
]

# Column mappings: FBref stat category → column name → DNA axis + normalisation params
# (col_name, axis_key, min_val, max_val, invert)
FBREF_COLUMN_MAP = {
    "misc": [
        ("Pressures", "press_intensity", 100, 600, False),
        ("Press%_att_3rd", "press_height", 15, 45, False),
    ],
    "possession": [
        ("Poss", "possession_dominance", 35, 75, False),
        ("PrgC", "transition_speed", 30, 120, False),
    ],
    "passing": [
        ("AvgLen", "directness", 18, 32, False),
        ("Crs", "width_of_attack", 5, 30, False),
    ],
    "defense": [
        ("Press%_def_3rd", "defensive_line_height", 10, 40, True),  # inverted: high def press = low line
    ],
    "misc_setpiece": [
        ("xG_setpiece_pct", "set_piece_reliance", 0, 40, False),
    ],
}


def _normalise(value: float, min_v: float, max_v: float, invert: bool) -> float:
    """Scale a raw FBref value to 0–100."""
    clamped = max(min_v, min(max_v, value))
    scaled = (clamped - min_v) / (max_v - min_v) * 100
    return round(100 - scaled if invert else scaled, 1)


def _extract_dna_from_fbref(dataframes: dict, team_name: str) -> Optional[dict]:
    """
    Given the dict of DataFrames from load_fbref_team_data(),
    extract and normalise the 8 DNA axes for a specific team.
    Returns None if the team isn't found.
    """
    dna = {}

    try:
        # Press intensity & height from misc
        misc = dataframes.get("misc")
        if misc is not None:
            # Filter to "For" table rows only and find team
            misc_for = misc[misc.get("Table_Type", "For") == "For"] if "Table_Type" in misc.columns else misc
            team_row = misc_for[misc_for.iloc[:, 0].astype(str).str.contains(team_name, case=False, na=False)]
            if not team_row.empty:
                row = team_row.iloc[0]
                # Pressures per 90
                for col in row.index:
                    col_str = str(col).lower()
                    if "pressures" in col_str and "%" not in col_str:
                        try:
                            dna["press_intensity"] = _normalise(float(row[col]), 100, 600, False)
                        except: pass
                    if "att 3rd" in col_str and "%" in col_str:
                        try:
                            dna["press_height"] = _normalise(float(str(row[col]).replace('%','')), 15, 45, False)
                        except: pass
                    if "def 3rd" in col_str and "%" in col_str:
                        try:
                            dna["defensive_line_height"] = _normalise(float(str(row[col]).replace('%','')), 10, 40, True)
                        except: pass

        # Possession
        poss_df = dataframes.get("possession")
        if poss_df is not None:
            poss_for = poss_df[poss_df.get("Table_Type","For") == "For"] if "Table_Type" in poss_df.columns else poss_df
            team_row = poss_for[poss_for.iloc[:,0].astype(str).str.contains(team_name, case=False, na=False)]
            if not team_row.empty:
                row = team_row.iloc[0]
                for col in row.index:
                    col_str = str(col).lower()
                    if col_str == "poss" or col_str == "possession":
                        try:
                            dna["possession_dominance"] = _normalise(float(str(row[col]).replace('%','')), 35, 75, False)
                        except: pass
                    if "prgc" in col_str or "progressive carries" in col_str:
                        try:
                            dna["transition_speed"] = _normalise(float(row[col]), 30, 120, False)
                        except: pass

        # Passing
        pass_df = dataframes.get("passing")
        if pass_df is not None:
            pass_for = pass_df[pass_df.get("Table_Type","For") == "For"] if "Table_Type" in pass_df.columns else pass_df
            team_row = pass_for[pass_for.iloc[:,0].astype(str).str.contains(team_name, case=False, na=False)]
            if not team_row.empty:
                row = team_row.iloc[0]
                for col in row.index:
                    col_str = str(col).lower()
                    if "avg len" in col_str or "avglen" in col_str:
                        try:
                            dna["directness"] = _normalise(float(row[col]), 18, 32, False)
                        except: pass
                    if col_str in ["crs", "crosses"]:
                        try:
                            dna["width_of_attack"] = _normalise(float(row[col]), 5, 30, False)
                        except: pass

        # Set piece reliance — estimate from shooting/misc if available
        shoot_df = dataframes.get("shooting")
        if shoot_df is not None:
            shoot_for = shoot_df[shoot_df.get("Table_Type","For") == "For"] if "Table_Type" in shoot_df.columns else shoot_df
            team_row = shoot_for[shoot_for.iloc[:,0].astype(str).str.contains(team_name, case=False, na=False)]
            if not team_row.empty:
                row = team_row.iloc[0]
                for col in row.index:
                    if "npxg" in str(col).lower() or "set" in str(col).lower():
                        try:
                            # Rough proxy: set piece xG as % of total xG
                            dna["set_piece_reliance"] = _normalise(float(row[col]), 0, 15, False)
                        except: pass

    except Exception as e:
        log_scrape(team_name, "fbref", "parse_error", str(e))

    # Fill any missing axes with the league median (50)
    for key in DNA_KEYS:
        if key not in dna:
            dna[key] = 50.0

    return dna if len(dna) >= 4 else None


def refresh_league_from_fbref(league_slug: str) -> dict:
    """
    Scrape FBref for the whole league, compute DNA for every team, write to DB.
    Returns summary of what was updated.
    """
    url = LEAGUE_FBREF_URLS.get(league_slug)
    if not url:
        return {"error": f"No FBref URL configured for league: {league_slug}"}

    # Check cache — don't hammer FBref more than once per 6 hours
    cache_key = f"fbref_league_{league_slug}"
    cached = cache_get(cache_key)
    if cached:
        return json.loads(cached)

    try:
        from services.scraper_bridge import get_fbref_team_data
        dataframes = get_fbref_team_data(url)
    except Exception as e:
        log_scrape(league_slug, "fbref", "fetch_error", str(e))
        return {"error": str(e)}

    if not dataframes:
        return {"error": "No data returned from FBref"}

    # Get team list from the first available DataFrame
    first_df = next(iter(dataframes.values()))
    # Team names are typically in the first column
    try:
        teams_col = first_df.iloc[:, 0].dropna().astype(str)
        team_names = [t for t in teams_col if t not in ("Squad", "vs. avg") and len(t) > 2]
    except Exception:
        team_names = []

    updated = []
    for team_name in team_names:
        dna = _extract_dna_from_fbref(dataframes, team_name)
        if not dna:
            continue

        archetype = classify_archetype(dna)
        slug = team_name.lower().replace(" ", "-").replace(".", "")

        # Upsert team + DNA
        upsert_team({
            "id": slug, "name": team_name, "slug": slug,
            "league": league_slug, "archetype": archetype,
            "drift_status": "stable",
            "last_updated": datetime.utcnow().isoformat()
        })
        upsert_team_dna(slug, dna, season="2024/25")
        log_scrape(slug, "fbref", "success", f"DNA updated: archetype={archetype}")
        updated.append({"team": team_name, "archetype": archetype, "dna": dna})

    result = {"updated": len(updated), "teams": updated, "league": league_slug}
    cache_set(cache_key, json.dumps(result), ttl_seconds=21600)  # 6h cache
    return result


def refresh_team_if_stale(team_id: str, league_slug: str = "premier-league") -> bool:
    """
    Called lazily per request. If data is >7 days old, triggers a full league refresh.
    Returns True if refresh happened.
    """
    if not is_data_stale(team_id, max_age_days=7):
        return False

    try:
        refresh_league_from_fbref(league_slug)
        return True
    except Exception as e:
        log_scrape(team_id, "lazy_refresh", "error", str(e))
        return False
