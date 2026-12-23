## Plugin

- **Id:**
- **Repository:**
- **What it imports** (bank, file format, country):

## Checklist

- [ ] The entry is added to `index/community.json`, kept sorted by `id`.
- [ ] The entry has a `kind` field set to `transactions` or `trades`.
- [ ] The repository is public and has a licence.
- [ ] `hedjr-plugin.json` is on the default branch, and its `id` matches the entry.
- [ ] Releases are tagged with the plain version (`1.0.0`) and carry `plugin.wasm`.
- [ ] The README says which exports it reads and how to get them from the bank.
- [ ] The repository has tests, ideally with an anonymised sample export.

Listing a plugin means a maintainer looked at it once. Future releases aren't
reviewed, and a plugin can be removed from every hedjr server if it misbehaves.
