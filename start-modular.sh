#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export PORT="${PORT:-3000}"
export ITRAGE_PREVIEW=modular

URL="http://localhost:${PORT}/modular-lab.html"
echo "Открываю модульный стенд: ${URL}"

if command -v xdg-open >/dev/null 2>&1; then
  (sleep 1 && xdg-open "$URL" >/dev/null 2>&1 || true) &
elif command -v open >/dev/null 2>&1; then
  (sleep 1 && open "$URL" >/dev/null 2>&1 || true) &
fi

if command -v node >/dev/null 2>&1; then
  exec node server.js
elif command -v python3 >/dev/null 2>&1; then
  exec python3 -m http.server "$PORT"
else
  echo "Нужен Node.js (18+) или Python 3, чтобы поднять локальный HTTP-сервер."
  exit 1
fi
