# Community plugin index tools. Run `just` to list recipes.

default:
    @just --list

[doc("Add a plugin to the index: fills in all fields from the loaded plugin")]
add-plugin id repo:
    scripts/fill-entry.sh {{id}} {{repo}}

[doc("Validate index/ changes in the working tree")]
validate:
    scripts/validate.sh

[doc("Remove a plugin from the index, with a reason")]
remove-plugin id reason:
    scripts/remove-plugin.sh {{id}} {{reason}}

[doc("Refresh download counts, commit and push if changed")]
update-stats:
    scripts/update-stats.sh
