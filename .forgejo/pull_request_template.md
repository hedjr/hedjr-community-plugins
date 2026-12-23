## Plugin

- **Id:** (your crate name without the `hedjr-plugin-` prefix)
- **Repository:**
- **What it imports** (bank, file format, country):

## Checklist

- [ ] The entry in `index/community.json` is complete (run `just add-plugin <id> <owner/repo>` to add it and fill in `name`, `author`, `description` and `kind`), kept sorted by `id`.
- [ ] The crate is named `hedjr-plugin-<id>`.
- [ ] The repository is public and has a licence.
- [ ] `hedjr-plugin.json` is on the default branch, and its `id` matches the entry.
- [ ] Releases are tagged with the plain version (`1.0.0`) and carry `plugin.wasm`.
- [ ] The README says which exports it reads and how to get them from the bank.
- [ ] The repository has tests, ideally with an anonymised sample export.

Listing a plugin means a maintainer looked at it once. Future releases aren't
reviewed, and a plugin can be removed from every hedjr server if it misbehaves.
