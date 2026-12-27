## Refuse a Bash older than 4.4 before anything else (see lib/bash_version.sh).
bash_version_supported "${BASH_VERSINFO[0]}" "${BASH_VERSINFO[1]}" || exit 1

## The checkout this launcher belongs to: the parent of the directory that holds
## it, symlinks resolved, so it works from anywhere and through a link on PATH.
declare -g CHECKOUT
CHECKOUT="$(checkout_from_launcher "$(readlink -f "${BASH_SOURCE[0]}")")"
