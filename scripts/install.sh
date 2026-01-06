#!/usr/bin/env bash
set -euo pipefail

APP_DIR="/opt/carwashx"
PYTHON=${PYTHON:-python3}
PORT=${PORT:-8000}
SYSTEM_USER=${SYSTEM_USER:-www-data}

if [[ $EUID -ne 0 ]]; then
  echo "Please run as root (use sudo)." >&2
  exit 1
fi

apt-get update -y
apt-get install -y python3 python3-venv python3-pip git

mkdir -p "$APP_DIR"
rsync -a --delete ./ "$APP_DIR"/
cd "$APP_DIR"

python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

if [[ ! -f .env ]]; then
  cp .env.example .env
  echo "Created default .env in $APP_DIR. Update ADMIN_TOKEN and ad pixels before starting." >&2
fi

cat >/etc/systemd/system/carwashx.service <<SERVICE
[Unit]
Description=CarwashX FastAPI service
After=network.target

[Service]
User=${SYSTEM_USER}
Group=${SYSTEM_USER}
WorkingDirectory=${APP_DIR}
EnvironmentFile=${APP_DIR}/.env
ExecStart=${APP_DIR}/.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port ${PORT}
Restart=always

[Install]
WantedBy=multi-user.target
SERVICE

systemctl daemon-reload
systemctl enable carwashx.service
systemctl restart carwashx.service

ufw allow ${PORT}/tcp || true

echo "Deployment finished. Visit http://<your-public-ip>:${PORT}".
