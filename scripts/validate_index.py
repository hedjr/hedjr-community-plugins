#!/usr/bin/env python3
"""Checks index/*.json against the rules hedjr servers apply.

Run from the repository root: python3 scripts/validate_index.py

With --partial, accepts pull-request entries that have only id and repo.
validate.sh fills in name, author, description and kind from the loaded
plugin, then runs this script again without --partial to require the full
entry.
"""

import argparse
import json
import re
import sys
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "--partial",
    action="store_true",
    help="accept pull-request entries with only id and repo",
)
args = parser.parse_args()

SCHEMA = 1
# Mirrors validate_plugin_id in hedjr's core/src/plugin/service.rs.
PLUGIN_ID = re.compile(r"^[a-z0-9][a-z0-9-]{1,63}$")
REPO_PART = re.compile(r"^[A-Za-z0-9_.-]+$")
# The plugins bundled into hedjr, from BUNDLED in core/src/plugin/bundled.rs.
# Update this when a core plugin is added or removed.
CORE_IDS = {"ynab-csv", "ofx"}
RESERVED_IDS = {"community", "install", "updates"}
KINDS = {"transactions", "trades"}

errors: list[str] = []


def error(message: str) -> None:
    errors.append(message)


def load(name: str) -> dict:
    path = Path("index") / name
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        error(f"{path} is missing")
        return {}
    except json.JSONDecodeError as e:
        error(f"{path} is not valid JSON: {e}")
        return {}
    if not isinstance(data, dict):
        error(f"{path} must be a JSON object")
        return {}
    if data.get("schema") != SCHEMA:
        error(f"{path}: \"schema\" must be {SCHEMA}")
    return data


def check_id(where: str, plugin_id: object) -> None:
    if not isinstance(plugin_id, str) or not PLUGIN_ID.match(plugin_id):
        error(f"{where}: id {plugin_id!r} must be 2-64 lower-case letters, digits and hyphens, starting with a letter or digit")
    elif plugin_id in CORE_IDS:
        error(f"{where}: id {plugin_id!r} belongs to a core plugin that ships with hedjr")
    elif plugin_id in RESERVED_IDS:
        error(f"{where}: id {plugin_id!r} is reserved")


def check_repo(where: str, repo: object) -> None:
    parts = repo.split("/") if isinstance(repo, str) else []
    if len(parts) != 2 or not all(REPO_PART.match(p) and p not in (".", "..") for p in parts):
        error(f"{where}: repo {repo!r} must be a Forgejo owner/repo")


def check_kind(where: str, entry: dict) -> None:
    if entry.get("kind") not in KINDS:
        error(f"{where}: \"kind\" must be \"transactions\" or \"trades\"")


def text_field(where: str, entry: dict, field: str) -> None:
    value = entry.get(field)
    if not isinstance(value, str) or not value.strip():
        error(f"{where}: \"{field}\" must be a non-empty string")


community = load("community.json")
removed = load("removed.json")
stats = load("stats.json")

listed_ids: set[str] = set()
listed_repos: set[str] = set()
plugins = community.get("plugins", [])
if not isinstance(plugins, list):
    error("index/community.json: \"plugins\" must be a list")
    plugins = []
for i, entry in enumerate(plugins):
    where = f"community.json plugins[{i}]"
    if not isinstance(entry, dict):
        error(f"{where} must be an object")
        continue
    if args.partial:
        for field in ("id", "repo"):
            text_field(where, entry, field)
        for field in ("name", "author", "description"):
            if field in entry:
                text_field(where, entry, field)
        if "kind" in entry:
            check_kind(where, entry)
    else:
        for field in ("id", "name", "author", "description", "repo"):
            text_field(where, entry, field)
        check_kind(where, entry)
    unknown = set(entry) - {"id", "name", "author", "description", "repo", "kind"}
    if unknown:
        error(f"{where}: unknown fields {sorted(unknown)}")
    check_id(where, entry.get("id"))
    check_repo(where, entry.get("repo"))
    plugin_id, repo = entry.get("id"), entry.get("repo")
    if isinstance(plugin_id, str):
        if plugin_id in listed_ids:
            error(f"{where}: id {plugin_id!r} is listed more than once")
        listed_ids.add(plugin_id)
    if isinstance(repo, str):
        if repo.lower() in listed_repos:
            error(f"{where}: repo {repo!r} is listed more than once")
        listed_repos.add(repo.lower())

ids = [e.get("id") for e in plugins if isinstance(e, dict) and isinstance(e.get("id"), str)]
if ids != sorted(ids):
    error("community.json: keep plugins sorted by id")

removed_entries = removed.get("removed", [])
if not isinstance(removed_entries, list):
    error("index/removed.json: \"removed\" must be a list")
    removed_entries = []
removed_ids: set[str] = set()
for i, entry in enumerate(removed_entries):
    where = f"removed.json removed[{i}]"
    if not isinstance(entry, dict):
        error(f"{where} must be an object")
        continue
    text_field(where, entry, "id")
    text_field(where, entry, "reason")
    removed_at = entry.get("removed_at")
    if removed_at is not None and not re.match(r"^\d{4}-\d{2}-\d{2}$", str(removed_at)):
        error(f"{where}: \"removed_at\" must be YYYY-MM-DD")
    plugin_id = entry.get("id")
    if isinstance(plugin_id, str):
        if plugin_id in removed_ids:
            error(f"{where}: id {plugin_id!r} is listed more than once")
        if plugin_id in listed_ids:
            error(f"{where}: {plugin_id!r} is removed but still listed in community.json")
        removed_ids.add(plugin_id)

downloads = stats.get("downloads", {})
if not isinstance(downloads, dict) or not all(
    isinstance(k, str) and isinstance(v, int) and v >= 0 for k, v in downloads.items()
):
    error("index/stats.json: \"downloads\" must map plugin ids to non-negative integers")

if errors:
    print("The plugin index has problems:", file=sys.stderr)
    for message in errors:
        print(f"  - {message}", file=sys.stderr)
    sys.exit(1)
print(f"Index OK: {len(listed_ids)} listed, {len(removed_ids)} removed")
