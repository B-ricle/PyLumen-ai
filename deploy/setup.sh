#!/usr/bin/env bash
# Sets up PyLumen on a fresh Ubuntu 24.04 server (for example AWS Lightsail).
# Run it on the server from inside the project folder:  bash deploy/setup.sh
# Safe to run again; it only updates what is already there.
set -euo pipefail

APP_DIR="$(cd "$(dirname "$0")/.." && pwd)"
echo "Setting up PyLumen in $APP_DIR for user $USER"

sudo apt-get update
sudo apt-get install -y docker.io python3-venv
sudo systemctl enable --now docker

# The app starts sandbox containers, so its user needs Docker access.
sudo usermod -aG docker "$USER"

python3 -m venv "$APP_DIR/.venv"
"$APP_DIR/.venv/bin/pip" install --upgrade pip
"$APP_DIR/.venv/bin/pip" install -r "$APP_DIR/requirements.txt"

# Download the sandbox image now, so the first Check Answer isn't slow.
sudo docker pull python:3.12-slim

sed "s|__USER__|$USER|g; s|__APP_DIR__|$APP_DIR|g" "$APP_DIR/deploy/pylumen.service" \
  | sudo tee /etc/systemd/system/pylumen.service > /dev/null
sudo systemctl daemon-reload
sudo systemctl enable pylumen

if [ -f "$APP_DIR/.env" ]; then
  chmod 600 "$APP_DIR/.env"
  sudo systemctl restart pylumen
  echo "Done. PyLumen is running on port 8501."
else
  echo "Almost done. Copy your .env into $APP_DIR (see deploy/DEPLOY.md), then run:"
  echo "  chmod 600 $APP_DIR/.env && sudo systemctl restart pylumen"
fi
