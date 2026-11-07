#!/usr/bin/env bash
# Refresh index/stats.json from Forgejo's release download counts, and commit
# and push it if anything changed. Run it by hand whenever you like.
#
# Usage: scripts/update-stats.sh
#
# FORGEJO_TOKEN is optional (listed repositories are public); FORGEJO_URL
# overrides the server.
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."

[[ "$(git branch --show-current)" == "main" ]] || { echo "Not on main." >&2; exit 1; }
[[ -z "$(git status --porcelain)" ]] || { echo "Working tree isn't clean." >&2; exit 1; }

git pull --ff-only --quiet
python3 scripts/update_stats.py
python3 scripts/validate_index.py

git add index/stats.json
if git diff --cached --quiet; then
	echo "Download counts unchanged."
	exit 0
fi
git commit --quiet -m "Update download counts"
git push --quiet
echo "Download counts updated and pushed."
