#!/usr/bin/env bash
# Precompile the full Quarto website into _site/ using freeze caching.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

echo "Precompiling Quarto website into _site/ (freeze: auto)..."
quarto render
echo "Done. Launch instant local preview with ./scripts/serve_site.sh"
