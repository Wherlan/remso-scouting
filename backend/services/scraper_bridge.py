"""
REMSO Scouting — Scraper Bridge
Central interface wrapping all 5 scraper modules with rate limiting.
"""
import sys
import os
import time
import random
from typing import Optional

# Add scrapers root to path
SCRAPERS_DIR = os.path.join(os.path.dirname(__file__), '..', 'scrapers')
sys.path.insert(0, SCRAPERS_DIR)
sys.path.insert(0, os.path.join(SCRAPERS_DIR, 'fbref'))
sys.path.insert(0, os.path.join(SCRAPERS_DIR, 'sofascore'))
sys.path.insert(0, os.path.join(SCRAPERS_DIR, 'transfermarkt'))
sys.path.insert(0, os.path.join(SCRAPERS_DIR, 'understat'))
sys.path.insert(0, os.path.join(SCRAPERS_DIR, 'whoscored'))

# Use local rate limiter shim (avoids hyphen import issues)
from services.rate_limiter import RateLimiter

_limiter = RateLimiter(max_requests=8, time_window=60)

def _safe_delay():
    time.sleep(random.uniform(1.5, 3.5))

# Lazy imports — only fail at call time, not at startup
def _try_import(module, func):
    try:
        mod = __import__(module)
        return getattr(mod, func)
    except Exception:
        return None

def get_fbref_team_data(url: str) -> dict:
    _limiter.wait_if_needed(); _safe_delay()
    fn = _try_import('fbref_team_data', 'load_fbref_team_data')
    return fn(url) if fn else {}

def get_sofascore_average_positions(match_id: str) -> Optional[dict]:
    _limiter.wait_if_needed(); _safe_delay()
    try:
        from sofascore_endpoints import SofaScoreAPI
        api = SofaScoreAPI()
        return api.get_average_positions(match_id)
    except Exception:
        return None

def get_sofascore_lineups(match_id: str) -> Optional[dict]:
    _limiter.wait_if_needed(); _safe_delay()
    try:
        from sofascore_endpoints import SofaScoreAPI
        api = SofaScoreAPI()
        return api.get_lineups(match_id)
    except Exception:
        return None

def get_understat_player_shots(player_url: str):
    _limiter.wait_if_needed(); _safe_delay()
    fn = _try_import('understat_shots_data', 'load_understat_shots_data')
    return fn(player_url) if fn else None

def get_whoscored_events(match_url: str):
    _limiter.wait_if_needed(); _safe_delay()
    fn = _try_import('whoscored_events_data', 'load_whoscored_events_data')
    return fn(match_url) if fn else None

def get_transfermarkt_info(url: str) -> dict:
    _limiter.wait_if_needed(); _safe_delay()
    fn = _try_import('transfermarkt_data', 'get_transfermarkt_player_info')
    return fn(url) if fn else {}

def parse_sofascore_positions(raw_data: dict) -> tuple:
    try:
        from sofascore_json import load_sofascore_json
        return load_sofascore_json(raw_data)
    except Exception:
        return None, None, None
