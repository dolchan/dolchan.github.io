#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 scripts/sync_profiles.py --scholar
python3 scripts/build_pdfs.py
echo "Sync and PDF build complete. Run 'git diff --stat' to review changes."
