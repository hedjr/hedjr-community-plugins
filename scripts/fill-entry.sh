#!/usr/bin/env bash
# Add or update the index entry for a plugin you're listing, without needing
# a pull request. Pass the plugin id and repository; the script loads the
# plugin the way hedjr does, fills in name, author, description and kind,
# and validates the result.
#
# Usage: scripts/fill-entry.sh <id> <owner/repo>
#
# Uses hedjr-plugin from PATH, or builds it from the hedjr-plugin-sdk checkout
# in HEDJR_PLUGIN_SDK_DIR (default: ../hedjr-plugin-sdk). FORGEJO_URL overrides
# the server (passed on to hedjr-plugin as HEDJR_PLUGIN_FORGE_URL).
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FORGEJO_URL="${FORGEJO_URL:-https://forgejo.example.com}"
HEDJR_PLUGIN_SDK_DIR="${HEDJR_PLUGIN_SDK_DIR:-$REPO_DIR/../hedjr-plugin-sdk}"
export HEDJR_PLUGIN_FORGE_URL="${HEDJR_PLUGIN_FORGE_URL:-$FORGEJO_URL}"

[[ $# -eq 2 ]] || { echo "Usage: $0 <id> <owner/repo>" >&2; exit 2; }
ID="$1"
REPO="$2"

cd "$REPO_DIR"

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

echo "==> Adding entry for $ID ($REPO) to index/community.json"
python3 - "$ID" "$REPO" <<'PYEOF'
import json
import re
import sys
from pathlib import Path

plugin_id, repo = sys.argv[1], sys.argv[2]

PLUGIN_ID = re.compile(r"^[a-z0-9][a-z0-9-]{1,63}$")
REPO_PART = re.compile(r"^[A-Za-z0-9_.-]+$")

if not PLUGIN_ID.match(plugin_id):
    print(f"FAIL: id '{plugin_id}' must be 2-64 lower-case letters, digits and hyphens, starting with a letter or digit", file=sys.stderr)
    sys.exit(1)
parts = repo.split("/")
if len(parts) != 2 or not all(REPO_PART.match(p) and p not in (".", "..") for p in parts):
    print(f"FAIL: repo '{repo}' must be a Forgejo owner/repo", file=sys.stderr)
    sys.exit(1)

path = Path("index/community.json")
community = json.loads(path.read_text(encoding="utf-8"))
entries = community.get("plugins", [])

# Remove any existing entry with the same id or repo, then add the new one.
entries = [e for e in entries if e.get("id") != plugin_id and e.get("repo", "").lower() != repo.lower()]
entries.append({"id": plugin_id, "repo": repo})
entries.sort(key=lambda e: e.get("id", ""))
community["plugins"] = entries

path.write_text(json.dumps(community, indent=2) + "\n", encoding="utf-8")
print(f"  Entry added: id={plugin_id} repo={repo}")
PYEOF

echo "==> Validating index/ (entries may have only id and repo)"
python3 scripts/validate_index.py --partial

if command -v hedjr-plugin >/dev/null 2>&1; then
	HEDJR_PLUGIN="hedjr-plugin"
else
	echo "==> Building hedjr-plugin from $HEDJR_PLUGIN_SDK_DIR"
	cargo build --quiet --release --manifest-path "$HEDJR_PLUGIN_SDK_DIR/Cargo.toml" -p hedjr-plugin
	HEDJR_PLUGIN="${CARGO_TARGET_DIR:-$HEDJR_PLUGIN_SDK_DIR/target}/release/hedjr-plugin"
fi

echo "==> Loading $REPO"
mkdir "$WORK/plugins"
plugin_json="$WORK/plugins/$(echo "$REPO" | tr '/' '_').json"
if ! "$HEDJR_PLUGIN" check-repo --json "$REPO" >"$plugin_json"; then
	echo "FAIL: $REPO failed validation" >&2
	exit 1
fi

echo "==> Filling index entry from the loaded plugin"
python3 scripts/fill_index.py --quiet index/community.json "$WORK/plugins"

echo "==> Validating the filled index/"
python3 scripts/validate_index.py

echo "Done. Review and commit the updated index/community.json."
