#!/usr/bin/env bash
set -euo pipefail
source_file="$(dirname -- "$0")/programming.md"
canonical="${XDG_CONFIG_HOME:-$HOME/.config}/agent-guidance/programming.md"
codex_dir="${CODEX_HOME:-$HOME/.codex}"
claude_dir="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
targets=("$codex_dir/AGENTS.md" "$claude_dir/CLAUDE.md" "$HOME/.gemini/GEMINI.md")
if [[ -s "$codex_dir/AGENTS.override.md" ]]; then
    echo "An existing Codex override takes precedence. Review $codex_dir/AGENTS.override.md before installing." >&2
    exit 1
fi
for target in "${targets[@]}"; do
    if [[ -e "$target" || -L "$target" ]]; then
        [[ -L "$target" && "$(readlink -- "$target")" == "$canonical" ]] || {
            echo "Existing instruction file requires a manual merge: $target" >&2
            exit 1
        }
    fi
done
mkdir -p -- "$(dirname -- "$canonical")"
if [[ -e "$canonical" || -L "$canonical" ]]; then
    echo "Keeping existing shared instructions at $canonical"
    [[ -f "$canonical" ]] || exit 1
else
    (set -o noclobber; cat -- "$source_file" > "$canonical")
fi
for target in "${targets[@]}"; do
    mkdir -p -- "$(dirname -- "$target")"
    [[ -L "$target" ]] || ln -s -- "$canonical" "$target"
    cmp -- "$canonical" "$target"
done
echo "Shared programming instructions: $canonical"
