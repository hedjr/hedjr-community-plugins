#!/usr/bin/env python3
"""Checks the files in index/ against the rules hedjr servers apply.

Usage: python3 scripts/validate_index.py [folder]     (default: index)

HEDJR_INDEX_ALLOW_LOOPBACK=1 also accepts http:// addresses on this computer, to
try the scripts with a test server.
"""

import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

INDEX = Path(sys.argv[1] if len(sys.argv) > 1 else "index")
SCHEMA = 1
# These mirror validate_plugin_id, RESERVED_IDS and CORE_PLUGIN_IDS in
# host/src/lib.rs of hedjr-plugin-sdk.
PLUGIN_ID = re.compile(r"[a-z0-9][a-z0-9-]{1,63}")
RESERVED_IDS = {"community", "install", "updates"}
CORE_IDS = {"ynab-csv", "ofx"}
LOOPBACK = {"127.0.0.1", "::1", "localhost"}

errors: list[str] = []


def error(message: str) -> None:
    errors.append(message)


def load(name: str) -> dict:
    path = INDEX / name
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
    if not isinstance(plugin_id, str) or not PLUGIN_ID.fullmatch(plugin_id):
        error(f"{where}: id {plugin_id!r} must be 2-64 lower-case letters, digits and hyphens, starting with a letter or digit")
    elif plugin_id in CORE_IDS:
        error(f"{where}: id {plugin_id!r} belongs to a core plugin that ships with hedjr")
    elif plugin_id in RESERVED_IDS:
        error(f"{where}: id {plugin_id!r} is reserved")


def check_url(where: str, url: object) -> None:
    """The project's https:// address, written the way hedjr normalises it, so
    that the same project can't be listed twice."""
    if not isinstance(url, str) or re.search(r"[\s\x00-\x1f]", url):
        error(f"{where}: url {url!r} must be the project's https:// address")
        return
    try:
        parts = urlsplit(url)
        host, port = parts.hostname, parts.port
    except ValueError:
        error(f"{where}: url {url!r} is not a valid URL")
        return
    test_server = (
        os.environ.get("HEDJR_INDEX_ALLOW_LOOPBACK") == "1" and parts.scheme == "http" and host in LOOPBACK
    )
    if not host or (parts.scheme != "https" and not test_server):
        error(f"{where}: url {url!r} must be the project's https:// address")
    elif "@" in parts.netloc:
        error(f"{where}: the url can't contain a user name or password")
    elif "?" in url or "#" in url:
        error(f"{where}: url {url!r} can't contain a query or a fragment")
    elif not parts.path.strip("/"):
        error(f"{where}: url {url!r} is the address of a site, not of a project")
    elif url.endswith(("/", ".git")) or parts.netloc != parts.netloc.lower() or port == 443:
        error(f"{where}: write url {url!r} in lower case up to the path, and without :443, .git or a slash at the end")


def text_field(where: str, entry: dict, field: str) -> None:
    value = entry.get(field)
    if not isinstance(value, str) or not value.strip():
        error(f"{where}: \"{field}\" must be a non-empty string")


community = load("community.json")
removed = load("removed.json")

listed_ids: set[str] = set()
listed_urls: set[str] = set()
plugins = community.get("plugins", [])
if not isinstance(plugins, list):
    error("index/community.json: \"plugins\" must be a list")
    plugins = []
for i, entry in enumerate(plugins):
    where = f"community.json plugins[{i}]"
    if not isinstance(entry, dict):
        error(f"{where} must be an object")
        continue
    unknown = set(entry) - {"id", "url"}
    if unknown:
        error(f"{where}: unknown fields {sorted(unknown)}; an entry has only id and url")
    check_id(where, entry.get("id"))
    check_url(where, entry.get("url"))
    plugin_id, url = entry.get("id"), entry.get("url")
    if isinstance(plugin_id, str):
        if plugin_id in listed_ids:
            error(f"{where}: id {plugin_id!r} is listed more than once")
        listed_ids.add(plugin_id)
    if isinstance(url, str):
        # Without case, because most hosts ignore it.
        if url.lower() in listed_urls:
            error(f"{where}: url {url!r} is listed more than once")
        listed_urls.add(url.lower())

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

if errors:
    print("The plugin index has problems:", file=sys.stderr)
    for message in errors:
        print(f"  - {message}", file=sys.stderr)
    sys.exit(1)
print(f"Index OK: {len(listed_ids)} listed, {len(removed_ids)} removed")
