# bdgt-plugins

The community plugin index for [bdgt](https://github.com/jonblack/bdgt). bdgt
reads the files in [`index/`](index) to list plugins under Settings → Plugins →
Community, show their download counts, and turn off plugins that have been
removed.

This repository doesn't contain any plugins, only the list. Each plugin lives
in its author's own repository and publishes `plugin.wasm` in its GitHub
releases.

## Writing a plugin

Start from bdgt's
[`plugin-template`](https://github.com/jonblack/bdgt/tree/main/plugin-template)
and follow
[docs/plugins.md](https://github.com/jonblack/bdgt/blob/main/docs/plugins.md).

## Listing your plugin

1. Publish at least one release using the template's release workflow.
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
