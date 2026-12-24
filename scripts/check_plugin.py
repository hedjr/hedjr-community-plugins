#!/usr/bin/env python3
"""Checks one published plugin before it's listed.

Usage: scripts/check_plugin.py <id> <url>

- `hedjr-plugin check-url` downloads the latest release, checks it the way hedjr
  does when installing it, and checks that its licence is an open-source one.
- The id in the plugin's manifest has to be the given one.
- The repository needs a licence file at its root. That's checked on GitHub,
  Forgejo and Gitea. For other hosts it prints a warning to check it by hand.

Uses hedjr-plugin from PATH, or builds it from the hedjr-plugin-sdk checkout in
HEDJR_PLUGIN_SDK_DIR (default: ../hedjr-plugin-sdk).
"""

import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
LICENCE_NAMES = ("license", "licence", "copying")
# Hosts that have the contents API of Forgejo and Gitea. Others may have it too.
FORGEJO_HOSTS = {"codeberg.org", "gitea.com"}


def fail(message: str) -> None:
    sys.exit(f"FAIL: {message}")


def find_tool() -> str:
    tool = shutil.which("hedjr-plugin")
    if tool:
        return tool
    sdk = Path(os.environ.get("HEDJR_PLUGIN_SDK_DIR", ROOT.parent / "hedjr-plugin-sdk")).resolve()
    if not (sdk / "Cargo.toml").exists():
        fail(
            "hedjr-plugin isn't on your PATH. Download it from "
            "https://github.com/hedjr/hedjr-plugin-sdk/releases"
        )
    print(f"  Building hedjr-plugin from {sdk}", file=sys.stderr)
    build = ["cargo", "build", "--quiet", "--release", "-p", "hedjr-plugin"]
    if subprocess.run(build, cwd=sdk).returncode != 0:
        fail("hedjr-plugin could not be built")
    target = Path(os.environ.get("CARGO_TARGET_DIR", "target"))
    return str(sdk / target / "release" / "hedjr-plugin")


def contents_api(url: str) -> str | None:
    """The address that lists the files at a repository's root, if there is one."""
    parts = urlsplit(url)
    path = unquote(parts.path).strip("/").split("/")
    if parts.hostname == "gitlab.com" or len(path) < 2:
        return None
    owner, repo = quote(path[-2]), quote(path[-1])
    if parts.hostname == "github.com":
        return f"https://api.github.com/repos/{owner}/{repo}/contents/"
    # A self-hosted server can be in a folder of its site.
    prefix = "".join(f"/{quote(part)}" for part in path[:-2])
    return f"{parts.scheme}://{parts.netloc}{prefix}/api/v1/repos/{owner}/{repo}/contents"


def root_files(url: str) -> list[str] | None:
    """The names of the files at the repository's root, or None if unknown."""
    api = contents_api(url)
    if api is None:
        return None
    request = urllib.request.Request(
        api, headers={"Accept": "application/json", "User-Agent": "hedjr-community-plugins"}
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            listing = json.load(response)
        return [entry["name"] for entry in listing if entry["type"] != "dir"]
    except (OSError, ValueError, KeyError, TypeError) as e:
        host = urlsplit(url).hostname
        if host == "github.com" or host in FORGEJO_HOSTS:
            fail(f"could not list the files of {url} to look for a licence file: {e}")
        return None


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    plugin_id, url = sys.argv[1:]

    check = subprocess.run([find_tool(), "check-url", "--json", url], stdout=subprocess.PIPE, text=True)
    if check.returncode != 0:
        fail(f"{url} can't be listed; see the message above")
    plugin = json.loads(check.stdout)
    if plugin["id"] != plugin_id:
        fail(f"the entry's id is '{plugin_id}', but {url} publishes '{plugin['id']}'")

    files = root_files(url)
    if files is None:
        print(f"WARNING: can't list the files of {url}. Check by hand that it has a licence file.", file=sys.stderr)
    elif not any(name.lower().startswith(LICENCE_NAMES) for name in files):
        fail(f"{url} has no licence file. Add the text of {plugin['license']} to the repository's root, as LICENSE")

    print(f"  OK: {plugin['name']} {plugin['version']} by {plugin['author']}, {plugin['kind']}, {plugin['license']}")


if __name__ == "__main__":
    main()
