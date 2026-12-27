# ADR-006: Bashly launcher for the Earbuilder container

- Status: accepted
- Date: 2026-12-27
- Related requirements / questions: Interloq refinement of the Earbuilder
  maintenance CLI, decisions Q1–Q3, and the user's `docker run` command given
  on 27 December 2026
- Decision owner: the user (product owner)

## Context

The Earbuilder container `interloq-earbuilder` was created by hand with a
`docker run` command. Starting it, opening a shell and starting Claude Code or
Codex in it should take one host-side command each. The commands must never
interrupt the web server running in the container. More commands are expected
later.

## Options

- A Docker Compose file with wrapper scripts. Rejected: the user does not keep
  the container settings in a Compose file (Q1), and Q3 puts the definition in
  the launcher.
- Hand-written shell scripts. Each is simple, but help text, argument parsing
  and extra commands would be repeated by hand.
- A Bashly-generated launcher (chosen). Bashly is free and MIT-licensed. It
  generates one dependency-free Bash script, with help text and one source file
  per command.

## Decision

- `launcher/` holds a Bashly source (`src/`), the generated and committed
  `launcher/earbuilder`, a Makefile (`generate`, `test`) and bats tests. Each
  command lives in its own file (`src/<name>_command.sh`), so adding a command
  means adding a file and regenerating (Q2).
- The commands are `start`, `shell`, `run` (Claude Code) and `codex`.
- The launcher holds the container definition in
  `src/lib/container_definition.sh`; there is no Compose file (Q1, Q3). The
  definition is the user's own `docker run` command, given in answer to a
  question on 27 December 2026 and recorded in that run's `user-decisions.md`,
  with three deliberate differences:
  - `--rm` is dropped, so a stopped container is resumed, not recreated.
  - `--detach` is added, so `start` runs in the background. `-it` is kept so
    the container's `bash` stays alive.
  - `$PWD` is replaced by the checkout resolved from the launcher's own
    location.
- Every command first ensures the container is running. A running container is
  left alone, a stopped one is started, and a missing one is created. Nothing
  is ever recreated, stopped or restarted.
- A mismatch means that the host source of the container's `/workspace` mount,
  compared after symlinks are resolved, differs from the resolved checkout.
  This includes a missing `/workspace` mount. A mismatch is reported with both
  paths, and nothing is done (exit status 1).
- Arguments to `run` and `codex` are forwarded losslessly. Bashly's
  `compact_short_flags` and `conjoined_flag_args` are off, and the raw command
  line (`command_line_args`) is forwarded instead of `other_args`, so that an
  internal `--` survives.
- The tracker token is passed as `--env INTERLOQ_GITHUB_TOKEN`, by name only.
- The launcher requires Bash 4.4 or later and refuses an older one with a
  clear message before any docker call, because it reads the container
  definition with `mapfile -d ''` and expands possibly empty arrays under
  `set -u`, both of which need 4.4 (Bashly's own preamble accepts 4.2).
- Taken from the reference launcher `bin/ilcli.bashly` in `mackler/interloq`:
  `strict: true`, `env: production`, normalisation turned off for
  pass-through, forwarding of the raw command line, and committing the
  generated script next to its source. That launcher's Compose-based
  container handling was not taken.

## Consequences

- The tests (`make -C launcher test`, also run by `make -C builder test`) use
  bats with a fake `docker` on the PATH, because Docker is not available in the
  container. The first start with real Docker is a manual check on the host,
  described in `launcher/README.md`. The `--tty` branch is not tested.
- Changing a mount, the image or the port means editing the definition and
  regenerating with Bashly 2.0.0. An existing container keeps its settings
  until it is removed.
- `earbuilder run -- --help` passes `-- --help` to Claude Code. Its own help
  is reached from `earbuilder shell`.

## Evidence and review

Revisit if the container is moved to Compose, or if the command names change
(for example `run` to `claude`).
