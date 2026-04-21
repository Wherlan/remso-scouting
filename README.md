# REMSO Scouting 🔵⚡

> **Tactical intelligence for football fans. Plain English. Real data.**

REMSO answers three questions every football fan asks:
- *How does my team play?*
- *Who plays like them?*
- *What happens when their style crashes into the opponent's style this weekend?*

Built on the 2024/25 Premier League season (Liverpool champions, Salah Golden Boot with 29 goals).

---

## Tech Stack

| Layer | Tech |
|-------|------|
| Frontend | React 18 + Vite + Tailwind CSS + Framer Motion |
| Charts | Recharts (radar, area, scatter, bar) + D3 (pitch SVG) |
| Backend | FastAPI (Python) |
| Database | SQLite (mock data seeded, scraper hooks wired) |
| State | Zustand |
| Scrapers | FBref, Sofascore, Transfermarkt, Understat, WhoScored |

---

## Quick Start

### 1. Backend

```bash
cd backend
pip install -r requirements.txt
python seed_data.py          # seeds 2024/25 PL data
uvicorn main:app --reload    # runs on http://localhost:8000
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev                  # runs on http://localhost:5173
```

Open http://localhost:5173

---

## Features

| Page | URL | Description |
|------|-----|-------------|
| Home | `/` | Hero search, featured stories, fixtures, drift alerts, archetype win rates |
| Team Profile | `/team/:slug` | Tactical radar, style timeline, manager eras, shot map, player heatmap |
| Clash Report | `/clash/:a/:b` | Pre-match tactical dossier with historical data |
| Archetype Explorer | `/archetypes` | All 6 playing styles explained |
| Drift Feed | `/drift` | Teams whose style has shifted this season |
| League Landscape | `/league/premier-league/landscape` | Interactive scatter of all 20 PL teams |

---

## Seeded 2024/25 Data

- **Champions**: Liverpool (84 pts, Arne Slot, 1st season)
- **Golden Boot**: Mohamed Salah (29 goals, 18 assists)
- **Relegated**: Leicester, Ipswich, Southampton
- **UCL**: Liverpool, Arsenal, Man City, Chelsea, Newcastle, Tottenham (via Europa League)
- All 20 teams seeded with tactical DNA, gameweek vectors, manager eras, historical clashes

---

## Deploying

### Render (Recommended — free tier)

1. Push to GitHub
2. Create two Render services from the repo:
   - **Web Service** (backend): Build = `pip install -r requirements.txt && python seed_data.py`, Start = `uvicorn main:app --host 0.0.0.0 --port 10000`
   - **Static Site** (frontend): Build = `npm install && npm run build`, Publish dir = `dist`
3. Update `vite.config.js` proxy to point at your Render backend URL

### Railway

```bash
# From repo root after pushing
railway up
```

### Vercel (Frontend only) + Railway (Backend)

Frontend: `vercel --prod` from `frontend/` folder  
Backend: Railway or Render

---

## Wiring Live Scrapers

The backend is pre-wired to use your existing scrapers. To activate live data:

```python
# backend/services/scraper_bridge.py
# All 5 scrapers are imported and wrapped with RateLimiter
# Call get_fbref_team_data(url) etc. from any service

# Example: refresh a team's DNA from FBref
from services.scraper_bridge import get_fbref_team_data
from services.tactical_dna import classify_archetype

data = get_fbref_team_data("https://fbref.com/en/comps/9/Premier-League-Stats")
# Parse → compute DNA → upsert to DB
```

---

## Folder Structure

```
remso-scouting/
├── backend/
│   ├── main.py              # FastAPI app
│   ├── routers/             # All API endpoints
│   ├── services/            # Tactical DNA, clash engine, scrapers
│   ├── scrapers/            # Your existing toolkit (copied in)
│   ├── db/database.py       # SQLite layer
│   ├── models/schemas.py    # Pydantic models
│   ├── seed_data.py         # Seeds 2024/25 PL data
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/      # All shared UI components
│   │   ├── pages/           # 6 page components
│   │   ├── hooks/           # Data fetching hooks
│   │   ├── store/           # Zustand store
│   │   └── utils/           # API, archetype config
│   ├── index.html
│   └── package.json
└── README.md
```

---

## Setting Up Supabase (Free Postgres)

### Step 1 — Create a Supabase project
1. Go to [supabase.com](https://supabase.com) → New Project (free tier, no card needed)
2. Choose a region close to your Render server (e.g. EU West for Europe, US East for US)
3. Wait ~2 minutes for the project to provision

### Step 2 — Get your connection string
1. In Supabase dashboard → **Settings** → **Database**
2. Scroll to **Connection string** → select **URI** tab
3. Copy the string — it looks like:
   `postgresql://postgres:[YOUR-PASSWORD]@db.xxxxxxxxxxxx.supabase.co:5432/postgres`
4. Replace `[YOUR-PASSWORD]` with the password you set when creating the project

### Step 3 — Add to Render
1. In your Render backend service → **Environment** tab
2. Add env var: `DATABASE_URL` = your Supabase URI string
3. Render will restart the service automatically

### Step 4 — Seed the data
On first deploy the `seed_data.py` script runs automatically (it's in the start command).
This populates all 20 PL teams, DNA vectors, manager eras, fixtures, and historical clashes.

### Step 5 — Refresh with live FBref data (optional)
Once deployed, hit this endpoint to pull real data from FBref:

```bash
curl -X POST https://your-render-url.onrender.com/api/admin/refresh/league/premier-league \
  -H "Authorization: Bearer YOUR_ADMIN_SECRET"
```

Your `ADMIN_SECRET` is shown in the Render environment panel (auto-generated).

### Keeping data fresh
Set up a weekly cron job (free on [cron-job.org](https://cron-job.org)) pointing at:
```
POST https://your-render-url.onrender.com/api/admin/refresh/league/premier-league
Authorization: Bearer YOUR_ADMIN_SECRET
```

---

## Supported Leagues (for live FBref refresh)

| League | Slug to use |
|--------|-------------|
| Premier League | `premier-league` |
| La Liga | `la-liga` |
| Bundesliga | `bundesliga` |
| Serie A | `serie-a` |
| Ligue 1 | `ligue-1` |

Add teams for other leagues to `seed_data.py` and their FBref URL to `services/live_data.py`.
