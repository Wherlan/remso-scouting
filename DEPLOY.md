# REMSO Scouting — Deploy Guide (Render Free Tier + Supabase)

## Prerequisites
- GitHub account with this repo pushed
- Supabase account (free, no card) — get your DATABASE_URL ready
- Render account (free)

---

## Step 1 — Backend on Render (Web Service)

1. Go to render.com → **New** → **Web Service**
2. Connect GitHub → select your `remso-scouting` repo
3. Fill in these exact fields:

   | Field | Value |
   |-------|-------|
   | **Name** | `remso-backend` |
   | **Root Directory** | `backend` |
   | **Runtime** | `Python 3` |
   | **Build Command** | `pip install -r requirements.txt` |
   | **Start Command** | `python seed_data.py && uvicorn main:app --host 0.0.0.0 --port $PORT` |
   | **Instance Type** | Free |

4. Scroll down to **Environment Variables** → click **Add Environment Variable**:

   | Key | Value |
   |-----|-------|
   | `DATABASE_URL` | *(paste your full Supabase URI here)* |
   | `ADMIN_SECRET` | *(make up any password, e.g. remso2024)* |

5. Click **Create Web Service**

Wait ~4 minutes. In the logs you should see `✅ Seed complete!` then `Uvicorn running`.

Copy the URL shown at the top — it looks like `https://remso-backend-xxxx.onrender.com`

---

## Step 2 — Frontend on Render (Static Site)

1. Go to render.com → **New** → **Static Site**
2. Connect the same GitHub repo
3. Fill in:

   | Field | Value |
   |-------|-------|
   | **Name** | `remso-frontend` |
   | **Root Directory** | `frontend` |
   | **Build Command** | `npm install && npm run build` |
   | **Publish Directory** | `dist` |

4. Add Environment Variable:

   | Key | Value |
   |-----|-------|
   | `VITE_API_URL` | `https://remso-backend-xxxx.onrender.com` ← your actual backend URL |

5. Click **Create Static Site**

Wait ~3 minutes. Your frontend URL will appear at the top of the page.

---

## Step 3 — Verify it works

Visit `https://remso-backend-xxxx.onrender.com/api/health`

You should see:
```json
{"status": "ok", "service": "REMSO Scouting", "db": "postgres"}
```

`"db": "postgres"` = Supabase is connected. If it says `"sqlite"`, the DATABASE_URL env var wasn't saved — go back to the backend service → Environment tab and re-add it.

---

## Local development (no Supabase needed)

```bash
# Backend (uses SQLite automatically when DATABASE_URL is not set)
cd backend
pip install -r requirements.txt
python seed_data.py
uvicorn main:app --reload

# Frontend (separate terminal)
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

---

## Refresh live FBref data

Once deployed, run this to pull real tactical data from FBref:

```bash
curl -X POST https://remso-backend-xxxx.onrender.com/api/admin/refresh/league/premier-league \
  -H "Authorization: Bearer YOUR_ADMIN_SECRET"
```

Set up a free weekly cron at cron-job.org pointing at this URL.
