#!/usr/bin/env bash
# Start a local server for Close Read. Usage: ./serve.sh [port]
# Then open http://localhost:<port>/  (default port 8000)
set -euo pipefail
cd "$(dirname "$0")"
PORT="${1:-8000}"
echo "Close Read → http://localhost:${PORT}/"
echo "  (a specific sheet: http://localhost:${PORT}/?sheet=behaalotcha)"
exec python3 -m http.server "$PORT"
