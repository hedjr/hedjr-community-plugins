#!/usr/bin/env bash
# Check a published plugin and add its entry to index/community.json. An entry
# with the same id gets the new address. The file only changes if every check
# passes.
#
# Usage: scripts/fill-entry.sh <id> <url>
#
# See scripts/check_plugin.py for the checks and where hedjr-plugin comes from.
set -euo pipefail

[[ $# -eq 2 ]] || { echo "Usage: $0 <id> <url>" >&2; exit 2; }
ID="$1"
URL="$2"

cd "$(dirname "${BASH_SOURCE[0]}")/.."
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
cp -r index "$WORK/index"

python3 - "$ID" "$URL" "$WORK/index/community.json" <<'PYEOF'
import json
import sys
from pathlib import Path

plugin_id, url, path = sys.argv[1], sys.argv[2], Path(sys.argv[3])
community = json.loads(path.read_text(encoding="utf-8"))
entries = community.get("plugins", [])
old = next((e for e in entries if e.get("id") == plugin_id), None)
if old and old.get("url") != url:
    print(f"NOTE: this moves {plugin_id} from {old.get('url')}. Its version has to be higher than the last one there.")
entries = [e for e in entries if e.get("id") != plugin_id] + [{"id": plugin_id, "url": url}]
community["plugins"] = sorted(entries, key=lambda e: e.get("id", ""))
path.write_text(json.dumps(community, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
PYEOF

echo "==> Validating the index with the new entry"
python3 scripts/validate_index.py "$WORK/index"

echo "==> Checking $URL"
python3 scripts/check_plugin.py "$ID" "$URL"

cp "$WORK/index/community.json" index/community.json
echo "Done. Review and commit index/community.json."
