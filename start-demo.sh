#!/usr/bin/env bash
# Starts the Veyora demo: API on http://localhost:8000 and website on http://localhost:3000.
# Run from anywhere:  ./start-demo.sh      Stop both with Ctrl+C.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

for port in 8000 3000; do
  if lsof -iTCP:"$port" -sTCP:LISTEN >/dev/null 2>&1; then
    echo "Port $port is already in use. Close the other server first (or run: lsof -iTCP:$port -sTCP:LISTEN)." >&2
    exit 1
  fi
done
[ -f "$ROOT/veyora-backend/.env" ] || { echo "Missing veyora-backend/.env (see README, 'Run locally')." >&2; exit 1; }
[ -x "$ROOT/veyora-backend/.venv/bin/uvicorn" ] || { echo "Missing veyora-backend/.venv. See README, 'Run locally'." >&2; exit 1; }
[ -d "$ROOT/veyora-web/node_modules" ] || { echo "Missing veyora-web/node_modules. Run 'npm install' in veyora-web first." >&2; exit 1; }

if [ ! -f "$ROOT/veyora-web/.next/BUILD_ID" ]; then
  echo "Building the website once (about a minute)..."
  (cd "$ROOT/veyora-web" && npm run build)
fi

cleanup() { trap - INT TERM EXIT; kill 0 2>/dev/null || true; }
trap cleanup INT TERM EXIT

(cd "$ROOT/veyora-backend" && exec .venv/bin/uvicorn app.main:app --port 8000) &
(cd "$ROOT/veyora-web" && exec npm run start -- -p 3000) &

echo
echo "Veyora demo starting:  website http://localhost:3000   staff http://localhost:3000/admin/login"
echo "Staff login: ADMIN_USERNAME / ADMIN_PASSWORD in veyora-backend/.env.   Stop with Ctrl+C."
wait
