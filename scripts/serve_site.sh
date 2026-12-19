#!/usr/bin/env bash
# Serve the precompiled _site/ directory locally with zero compile wait.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

PORT="${PORT:-4200}"

if [ ! -f "_site/index.html" ]; then
  echo "_site/index.html not found — running initial quarto render..."
  quarto render
fi

echo "Serving precompiled site at http://localhost:${PORT} (Ctrl+C to stop)"
python3 -m http.server "${PORT}" --directory _site
