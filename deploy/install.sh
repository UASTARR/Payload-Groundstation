#!/bin/bash

# AI generated script to install the payload ground station on an Ubuntu system.

set -euo pipefail

USER_NAME="${SUDO_USER:-$USER}"
HOME_DIR="$(eval echo "~$USER_NAME")"
APP_DIR="$HOME_DIR/payload_groundstation"
NGINX_DIR="$APP_DIR/deploy/ubuntu/nginx"

echo "==> Installing system packages"
sudo apt update
sudo apt install -y python3 python3-venv python3-pip nginx curl

if ! command -v tailscale >/dev/null 2>&1; then
  echo "==> Installing Tailscale"
  curl -fsSL https://tailscale.com/install.sh | sh
  echo "Run: sudo tailscale up"
fi

echo "==> Backend venv"
cd "$APP_DIR/backend"
python3 -m venv venv
./venv/bin/pip install -r requirements.txt

echo "==> Frontend build (requires Node/npm on PATH)"
if command -v npm >/dev/null 2>&1; then
  cd "$APP_DIR/frontend"
  npm install
  VITE_BASE=/payload/ npm run build
  sudo mkdir -p /var/www/payload
  sudo cp -r dist/* /var/www/payload/
  if ! sudo test -f /var/www/payload/index.html; then
    echo "ERROR: /var/www/payload/index.html missing - frontend build failed?"
    exit 1
  fi
else
  echo "SKIP: npm not found. Build frontend manually:"
  echo "  cd frontend && VITE_BASE=/payload/ npm run build"
  echo "  sudo cp -r dist/* /var/www/payload/"
fi

echo "==> Installing systemd unit"
sudo sed "s|User=payload|User=$USER_NAME|g; s|/home/payload|$HOME_DIR|g" \
  "$APP_DIR/deploy/ubuntu/payload-backend.service" \
  | sudo tee /etc/systemd/system/payload-backend.service >/dev/null
sudo systemctl daemon-reload
sudo systemctl enable payload-backend

echo "==> Installing nginx configs"
sudo mkdir -p /var/www/html
sudo cp "$NGINX_DIR/www-html/index.html" /var/www/html/index.html
sudo cp "$NGINX_DIR/conf.d/websocket-map.conf" /etc/nginx/conf.d/websocket-map.conf
sudo cp "$NGINX_DIR/sites-available/default" /etc/nginx/sites-available/default
sudo ln -sf /etc/nginx/sites-available/default /etc/nginx/sites-enabled/default
sudo rm -f /etc/nginx/sites-enabled/payload
sudo rm -f /etc/nginx/sites-enabled/default.bak
sudo nginx -t
sudo systemctl enable nginx

sudo usermod -aG dialout "$USER_NAME" || true

echo ""
echo "Done. Next steps:"
echo "  1. sudo tailscale up"
echo "  2. sudo systemctl start payload-backend nginx"
echo "  3. Configure phone hotspot in netplan, then: sudo netplan apply"
echo "  4. Open http://<pi-ip>/payload/"
