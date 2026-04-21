"""REMSO Scouting — Fixtures router."""
from fastapi import APIRouter
from db.database import get_upcoming_fixtures
from services.archetype_config import ARCHETYPES

router = APIRouter()


@router.get("/upcoming")
def get_upcoming():
    fixtures = get_upcoming_fixtures(limit=8)
    enriched = []
    for f in fixtures:
        arch_h = ARCHETYPES.get(f.get("home_archetype", ""), {})
        arch_a = ARCHETYPES.get(f.get("away_archetype", ""), {})
        enriched.append({
            **f,
            "home_archetype_label": arch_h.get("label"),
            "home_archetype_color": arch_h.get("color"),
            "home_archetype_icon": arch_h.get("icon"),
            "away_archetype_label": arch_a.get("label"),
            "away_archetype_color": arch_a.get("color"),
            "away_archetype_icon": arch_a.get("icon"),
        })
    return enriched
