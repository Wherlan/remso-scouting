"""REMSO Scouting — Pydantic response schemas."""
from pydantic import BaseModel
from typing import Optional, List, Dict, Any


class TacticalDNA(BaseModel):
    press_intensity: float = 50
    press_height: float = 50
    possession_dominance: float = 50
    directness: float = 50
    width_of_attack: float = 50
    transition_speed: float = 50
    defensive_line_height: float = 50
    set_piece_reliance: float = 50


class TeamBase(BaseModel):
    id: str
    name: str
    slug: str
    league: Optional[str]
    league_position: Optional[int]
    badge_url: Optional[str]
    archetype: Optional[str]
    drift_status: str = "stable"


class TeamProfile(TeamBase):
    dna: Optional[TacticalDNA]
    archetype_label: Optional[str]
    archetype_color: Optional[str]
    archetype_icon: Optional[str]
    archetype_tagline: Optional[str]
    auto_summary: Optional[str]
    style_twins: List[Dict] = []
    recent_form: List[str] = []


class GameweekVector(BaseModel):
    gameweek: int
    match_date: str
    press_intensity: float
    press_height: float
    possession_dominance: float
    directness: float
    width_of_attack: float
    transition_speed: float
    defensive_line_height: float
    set_piece_reliance: float
    goals_for: int
    goals_against: int
    result: str
    manager_name: Optional[str]


class ManagerEra(BaseModel):
    id: int
    manager_name: str
    nationality: Optional[str]
    start_date: str
    end_date: Optional[str]
    games_managed: int
    win_rate: float
    goals_per_game: float
    goals_conceded_per_game: float
    archetype: str
    era_dna: Dict[str, float]
    delta_vs_previous: Optional[Dict]


class Shot(BaseModel):
    x: float
    y: float
    xg: float
    result: str
    minute: int
    situation: str
    shot_type: str
    date: str


class ShotMapSummary(BaseModel):
    total_shots: int
    total_xg: float
    goals: int
    shots_on_target: int
    avg_xg_per_shot: float
    from_open_play_pct: float
    from_set_pieces_pct: float


class ShotMapData(BaseModel):
    team: str
    season: str
    summary: ShotMapSummary
    shots: List[Shot]


class PlayerPosition(BaseModel):
    name: str
    position: str
    shirt: int
    avg_x: float
    avg_y: float
    rating: float
    total_touches: int


class TouchEvent(BaseModel):
    x: float
    y: float
    type: str
    minute: int


class PlayerHeatmapData(BaseModel):
    player: str
    touches: List[TouchEvent]
    territory_label: str
    total_touches: int


class TeamPositionData(BaseModel):
    match_id: str
    team: str
    players: List[PlayerPosition]
    selected_player_heatmap: Optional[PlayerHeatmapData]


class ClashStats(BaseModel):
    archetype_a: str
    archetype_b: str
    win_rate_a: float
    win_rate_b: float
    draw_rate: float
    goals_per_game: float
    btts_pct: float
    over_2_5_pct: float
    first_goal_before_ht_pct: float
    style_clash_rating: float
    total_sample: int


class HistoricalMatch(BaseModel):
    team_a: str
    team_b: str
    score_a: int
    score_b: int
    date: str
    competition: str
    style_clash_rating: Optional[float]


class ClashReport(BaseModel):
    team_a: TeamProfile
    team_b: TeamProfile
    stats: ClashStats
    historical_matches: List[HistoricalMatch]
    story_bullets: List[str]
    drift_warning: Optional[str]


class TeamDot(BaseModel):
    id: str
    name: str
    abbr: str
    archetype: str
    color: str
    x: float
    y: float
    size: float
    is_drifting: bool
    league_position: Optional[int]


class LandscapeData(BaseModel):
    league: str
    x_axis: str
    y_axis: str
    size_metric: str
    teams: List[TeamDot]


class DriftAlert(BaseModel):
    team_id: str
    team_name: str
    team_slug: str
    archetype_before: str
    archetype_now: str
    axes_changed: List[Dict]
    probable_cause: str
    gameweeks_ago: int


class FixtureCard(BaseModel):
    home_team_id: str
    away_team_id: str
    home_name: str
    away_name: str
    home_slug: str
    away_slug: str
    home_archetype: Optional[str]
    away_archetype: Optional[str]
    match_date: str
    competition: Optional[str]
