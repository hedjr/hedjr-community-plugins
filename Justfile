# Community plugin index tools. Run `just` to list recipes.

default:
    @just --list

[doc("Check a published plugin and add it to the index, or change its address")]
add-plugin id url:
    scripts/fill-entry.sh {{quote(id)}} {{quote(url)}}

[doc("Validate index/, and the plugins of new or changed entries")]
validate:
    scripts/validate.sh

[doc("Remove a plugin from the index, with a reason")]
remove-plugin id reason:
    scripts/remove-plugin.sh {{quote(id)}} {{quote(reason)}}
