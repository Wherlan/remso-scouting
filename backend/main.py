"""REMSO Scouting — FastAPI application."""
from dotenv import load_dotenv
load_dotenv()  # must be first — loads .env before anything reads os.environ

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from db.database import init_db, USE_POSTGRES, _rows, _row
from routers import teams, clash, archetypes, fixtures, drift, shots, heatmap, landscape
from routers.admin import router as admin_router


def _auto_seed_if_empty():
    """Seed the database on first boot if teams table is empty."""
    try:
        result = _row("SELECT COUNT(*) as c FROM teams")
        count = result.get("c") or result.get("count") or 0
        if int(count) == 0:
            print("==> Database is empty, running seed_data.py...")
            import seed_data
            seed_data.seed()
            print("==> Auto-seed complete.")
    except Exception as e:
        print(f"==> Auto-seed check failed: {e}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    _auto_seed_if_empty()
    yield


app = FastAPI(title="REMSO Scouting API", version="1.0.0", lifespan=lifespan)

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])

app.include_router(teams.router,      prefix="/api/team",       tags=["teams"])
app.include_router(clash.router,      prefix="/api/clash",      tags=["clash"])
app.include_router(archetypes.router, prefix="/api/archetypes", tags=["archetypes"])
app.include_router(fixtures.router,   prefix="/api/fixtures",   tags=["fixtures"])
app.include_router(drift.router,      prefix="/api/drift",      tags=["drift"])
app.include_router(shots.router,      prefix="/api/team",       tags=["shots"])
app.include_router(heatmap.router,    prefix="/api/match",      tags=["heatmap"])
app.include_router(landscape.router,  prefix="/api/league",     tags=["landscape"])
app.include_router(admin_router,      prefix="/api/admin",      tags=["admin"])


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "REMSO Scouting",
            "db": "postgres" if USE_POSTGRES else "sqlite"}


@app.get("/api/search")
def search(q: str):
    like_op = "ILIKE" if USE_POSTGRES else "LIKE"
    return _rows(
        f"SELECT id,name,slug,league,archetype,badge_url FROM teams WHERE name {like_op} %s LIMIT 8",
        (f"%{q}%",)
    )
