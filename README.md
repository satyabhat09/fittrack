# FitTrack

A production-ready fitness tracking web app. Flask + PostgreSQL + Redis backend,
Bootstrap 5 + Chart.js frontend, with ExerciseDB, Nutritionix, Strava OAuth, and
OpenWeather integrations. Deploys to Render.

## Architecture

```
Browser (Bootstrap 5 + Chart.js + fetch-based JS)
        │
Gunicorn (3 workers) → Flask App
        │
┌───────┼────────────┬─────────────┐
PostgreSQL          Redis      External APIs
(data)         (cache + rate    (ExerciseDB, Nutritionix,
                 limiting)        Strava, OpenWeather)
```

See `app/` for the full breakdown: blueprints (auth, dashboard, workouts,
nutrition, integrations) handle pages; `app/api/` holds the JSON API consumed
by frontend JS; `app/services/` isolates all third-party API calls.

## Local Setup (macOS / Linux)

```bash
# 1. Clone and enter the project
cd fittrack

# 2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Copy environment template and fill in secrets
cp .env.example .env
python3 -c "import secrets; print(secrets.token_hex(32))"   # paste into SECRET_KEY
python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"  # paste into TOKEN_ENCRYPTION_KEY

# 5. Start Postgres + Redis locally (example via Docker)
docker run -d --name fittrack-pg -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=fittrack_dev -p 5432:5432 postgres:16
docker run -d --name fittrack-redis -p 6379:6379 redis:7

# Then set in .env:
# DATABASE_URL=postgresql://postgres:postgres@localhost:5432/fittrack_dev
# REDIS_URL=redis://localhost:6379/0

# 6. Load environment variables and run migrations
export $(grep -v '^#' .env | xargs)   # or use python-dotenv / direnv
export FLASK_APP=wsgi:app
flask db upgrade

# 7. Run the dev server
flask run
# App is now live at http://localhost:5000
```

## Local Setup (Windows / PowerShell)

```powershell
cd fittrack
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env

python -c "import secrets; print(secrets.token_hex(32))"
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
# Paste outputs into .env (SECRET_KEY, TOKEN_ENCRYPTION_KEY)

# Start Postgres + Redis (Docker Desktop must be running)
docker run -d --name fittrack-pg -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=fittrack_dev -p 5432:5432 postgres:16
docker run -d --name fittrack-redis -p 6379:6379 redis:7

$env:FLASK_APP="wsgi:app"
flask db upgrade
flask run
```

## Running Tests

```bash
pip install pytest
pytest tests/ -v
```

## Getting API Keys

| Service | Where to get it |
|---|---|
| ExerciseDB | [RapidAPI ExerciseDB](https://rapidapi.com/justin-WFnsXH_t6/api/exercisedb) — subscribe, copy your RapidAPI key |
| Nutritionix | [developer.nutritionix.com](https://developer.nutritionix.com) — free tier app ID + key |
| Strava | [strava.com/settings/api](https://www.strava.com/settings/api) — create an app, get Client ID/Secret |
| OpenWeather | [openweathermap.org/api](https://openweathermap.org/api) — free tier API key |

## Deploying to Render

1. Push this repo to GitHub.
2. In Render, click **New > Blueprint** and point it at this repo — `render.yaml` defines the web service, Postgres database, and Redis instance automatically.
3. After the first deploy, go to the web service's **Environment** tab and fill in the `sync: false` variables manually: `EXERCISEDB_API_KEY`, `NUTRITIONIX_APP_ID`, `NUTRITIONIX_API_KEY`, `STRAVA_CLIENT_ID`, `STRAVA_CLIENT_SECRET`, `STRAVA_REDIRECT_URI`, `OPENWEATHER_API_KEY`.
4. For `STRAVA_REDIRECT_URI`, use `https://<your-render-app>.onrender.com/integrations/strava/callback` — and register that same URL in your Strava API app settings.
5. Render runs `flask db upgrade` automatically on every deploy (see `release` line in `Procfile`).

## Scaling Notes

- **Stateless app servers**: Gunicorn workers hold no session state — scale horizontally by increasing Render instance count/plan with zero code changes.
- **Database**: composite indexes on `(user_id, date)` for both workouts and nutrition logs keep dashboard queries fast as rows grow into the millions. Watch for slow queries via Render's Postgres metrics; add read replicas before you need them, not after.
- **Redis**: currently used for response caching (ExerciseDB/weather lookups) and rate limiting. As traffic grows, this is also where you'd add session storage and Celery as a task queue.
- **Background jobs**: Strava sync currently runs synchronously inside the request. At scale, move `sync_recent_activities` into a Celery task triggered by a webhook or periodic schedule instead of blocking the request thread.
- **External API quotas**: all third-party calls are isolated in `app/services/`. If ExerciseDB or Nutritionix rate-limit you, the fix is centralized — add backoff/caching once in the relevant service file.
