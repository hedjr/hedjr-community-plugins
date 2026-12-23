#!/usr/bin/env bash
# Remove a plugin from the community index. Takes the plugin id and a reason;
# removes the entry from index/community.json, adds it to index/removed.json
# with the reason and today's date, and drops its download count from
# index/stats.json. Then validates all three files.
#
# Usage: scripts/remove-plugin.sh <id> <reason>
#
# Needs python3.
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

[[ $# -eq 2 ]] || { echo "Usage: $0 <id> <reason>" >&2; exit 2; }
ID="$1"
REASON="$2"

cd "$REPO_DIR"

echo "==> Removing $ID from the index"
python3 - "$ID" "$REASON" <<'PYEOF'
import json
import sys
from datetime import date
from pathlib import Path

plugin_id, reason = sys.argv[1], sys.argv[2]

community_path = Path("index/community.json")
removed_path = Path("index/removed.json")
stats_path = Path("index/stats.json")

community = json.loads(community_path.read_text(encoding="utf-8"))
removed = json.loads(removed_path.read_text(encoding="utf-8"))
stats = json.loads(stats_path.read_text(encoding="utf-8"))

entries = community.get("plugins", [])
entry = next((e for e in entries if e.get("id") == plugin_id), None)
if entry is None:
    print(f"FAIL: no entry with id '{plugin_id}' in community.json", file=sys.stderr)
    sys.exit(1)

already = next((r for r in removed.get("removed", []) if r.get("id") == plugin_id), None)
if already is not None:
    print(f"FAIL: '{plugin_id}' is already in removed.json", file=sys.stderr)
    sys.exit(1)

community["plugins"] = [e for e in entries if e.get("id") != plugin_id]
removed.setdefault("removed", []).append({
    "id": plugin_id,
    "reason": reason,
    "removed_at": date.today().isoformat(),
})
removed["removed"].sort(key=lambda r: r.get("id", ""))
stats.get("downloads", {}).pop(plugin_id, None)

community_path.write_text(json.dumps(community, indent=2) + "\n", encoding="utf-8")
removed_path.write_text(json.dumps(removed, indent=2) + "\n", encoding="utf-8")
stats_path.write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")

print(f"  Removed '{plugin_id}' from community.json")
print(f"  Added to removed.json: reason={reason!r}")
print(f"  Dropped download count from stats.json")
PYEOF

echo "==> Validating index/"
python3 scripts/validate_index.py

echo "Done. Review and commit the updated index/ files."
