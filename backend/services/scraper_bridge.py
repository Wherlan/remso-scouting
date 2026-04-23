"""
REMSO Scouting — Scraper Bridge
Central interface to all scrapers with rate limiting and safe fallbacks.
"""
import sys, os, time, random
from typing import Optional

# Add scrapers dir to path
_SCRAPERS = os.path.join(os.path.dirname(__file__), '..', 'scrapers')
_CC = os.path.join(_SCRAPERS, 'scraping-countermeasures')
sys.path.insert(0, _SCRAPERS)
sys.path.insert(0, _CC)

try:
    from rate_limiter import RateLimiter
except ImportError:
    class RateLimiter:
        def wait_if_needed(self): pass

_limiter = RateLimiter(max_requests=8, time_window=60)

def _delay():
    time.sleep(random.uniform(1.5, 3.5))

def _safe_import(module_path, func_name):
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("mod", module_path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return getattr(mod, func_name, None)
    except Exception:
        return None

def get_fbref_team_data(url: str) -> dict:
    _limiter.wait_if_needed()
    _delay()
    fn = _safe_import(os.path.join(_SCRAPERS, 'fbref', 'fbref_team_data.py'), 'load_fbref_team_data')
    return fn(url) if fn else {}

def get_sofascore_average_positions(match_id: str):
    _limiter.wait_if_needed()
    _delay()
    fn = _safe_import(os.path.join(_SCRAPERS, 'sofascore', 'sofascore_endpoints.py'), 'SofaScoreAPI')
    if fn:
        try:
            return fn().get_average_positions(match_id)
        except Exception:
            pass
    return None

def get_understat_player_shots(player_url: str):
    _limiter.wait_if_needed()
    _delay()
    fn = _safe_import(os.path.join(_SCRAPERS, 'understat', 'understat_shots_data.py'), 'load_understat_shots_data')
    return fn(player_url) if fn else None
