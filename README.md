# CarwashX

Marketing-ready booking site for a Gothenburg car wash. The app uses FastAPI with server-rendered pages and a simple admin panel for updating booking status.

## Features
- Booking form with name, contact, vehicle, service, preferred time, and notes.
- Admin management panel with status updates (pending/confirmed/completed/cancelled).
- Analytics-ready: Meta Pixel, Google Tag, and TikTok Pixel IDs are read from the environment and injected into the page.
- SEO-friendly copy targeted at Gothenburg with responsive design.
- SQLite by default; swap to Postgres or another database via `DATABASE_URL`.

## Quickstart (local)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # edit ADMIN_TOKEN and pixel IDs
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
Visit `http://localhost:8000` for the booking form. Access `http://localhost:8000/manage?secret=<ADMIN_TOKEN>` for the admin view.

## Automated Ubuntu install (Google Cloud friendly)
Preferred host: a fresh Ubuntu 22.04 LTS or 24.04 LTS image on Google Compute Engine (e2-medium or better works well). These images include `systemd`, which the installer uses for the service. Run the installer as root or with sudo:
```bash
sudo bash scripts/install.sh
```
The script installs Python, creates a virtualenv in `/opt/carwashx`, copies the repo, sets up a systemd service, opens the chosen port (default 8000), and starts the app. Update `/opt/carwashx/.env` with your IDs and `ADMIN_TOKEN`.

## Environment variables
- `DATABASE_URL`: SQLAlchemy connection string (default `sqlite:///./carwashx.db`).
- `ADMIN_TOKEN`: required for `/manage` and status changes.
- `META_PIXEL_ID`, `GOOGLE_TAG_ID`, `TIKTOK_PIXEL_ID`: analytics IDs inserted into the page if set.
- `SITE_NAME`: branding text (default `CarwashX Gothenburg`).

## Database notes
SQLite is enabled by default for simplicity. To use Postgres, set `DATABASE_URL=postgresql+psycopg2://user:pass@host:5432/dbname` and install `psycopg2-binary` if needed.
