# bdgt-plugins

The community plugin index for [bdgt](https://hedjr.com). bdgt
reads the files in [`index/`](index) to list plugins under Settings → Plugins →
Community, show their download counts, and turn off plugins that have been
removed.

This repository doesn't contain any plugins, only the list. Each plugin lives
in its author's own public repository on the same Forgejo server and
publishes `plugin.wasm` in its releases.

## Writing a plugin

Follow bdgt's
[Writing a plugin](https://hedjr.com/docs/writing-plugins.html).

## Listing your plugin

1. Publish at least one release with `plugin.wasm` attached.
2. Open a pull request adding your entry to `index/community.json`, keeping
   the list sorted by `id`.
3. CI downloads your newest release and loads it the way bdgt does. A
   maintainer reviews your plugin once.

After it's merged, bdgt picks up new releases you tag automatically; you don't
need another pull request.

## Reporting a plugin

[Open an issue](../../issues/new?template=remove-plugin.md). Plugins that are
removed go into `index/removed.json` and are turned off on every bdgt server
within about six hours, with the reason shown to users.

## Files

| File | Written by | Purpose |
|---|---|---|
| `index/community.json` | Pull requests | Listed plugins |
| `index/removed.json` | Maintainers | Plugins turned off everywhere |
| `index/stats.json` | The daily stats workflow | Download counts |
