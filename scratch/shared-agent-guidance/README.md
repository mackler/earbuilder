# One shared programming guide

From a host terminal, run `bash install.sh` in this directory. Edit the installed copy at `${XDG_CONFIG_HOME:-$HOME/.config}/agent-guidance/programming.md` thereafter. The installer links that copy into the user instruction paths for Codex, Claude Code and Antigravity. It preserves existing instruction files and reports conflicts. Start a new agent session to load the guidance.

## Project containers

The inspected Compose configurations give agents separate home-directory volumes. A host symlink alone cannot cross that boundary. In each applicable agent service, add read-only file mounts alongside its existing volume mounts. For the inspected containers running as node, use the relevant entries below. If XDG_CONFIG_HOME is customized, substitute the installed file's actual absolute path on the left.

```yaml
volumes:
  - "${HOME}/.config/agent-guidance/programming.md:/home/node/.claude/CLAUDE.md:ro"
  - "${HOME}/.config/agent-guidance/programming.md:/home/node/.codex/AGENTS.md:ro"
```

Recreate the service to apply its mounts. An agent configured with a different home needs the corresponding destination. Check for an existing instruction file or Codex override inside the volume before mounting. In a fresh session, check that the agent can summarize the type-first TDD cycle and the repository-specific release rules.

## Extraction record

| Project | General principle retained | Detail belonging to that project |
|---|---|---|
| iou-notes | Types first, constructor invariants, behavior list, observed failure, immutable values, tested revision | Dated approval comments for mutation, per-stack commands, deployment jobs and Interloq commit timing |
| interloq-dev | Pure core, typed failures, exhaustive variants, refactoring with unchanged tests, property and seam tests | Effect APIs, exact dependency pins, worktree workflow and release branch |
| trading | Releasable mainline, full checks before release, explicit errors and language-appropriate implementation | Go loops, exact test command, fast-forward history, direct master commits and user-only push |
| komfy-claude | Immutable data, total functions and explicit effect boundaries | Haskell/PureScript stack, PostgreSQL schema and recipe import policy |
| bookkeeping | No checked-out instruction files found. The directory contained only .git and HEAD had no commit. | No general rule inferred |

Discovery references: [Codex](https://developers.openai.com/codex/guides/agents-md/), [Claude Code](https://code.claude.com/docs/en/memory), [Antigravity](https://antigravity.google/docs/customization-discovery/?tab=cli).
