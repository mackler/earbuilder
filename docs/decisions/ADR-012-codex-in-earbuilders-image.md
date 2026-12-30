# ADR-012: Codex in Earbuilder's image

- Status: accepted
- Date: 2026-12-30
- Related requirements / questions: Interloq task "Put Codex on the PATH in
  Earbuilder's image, for the authoring command and the launcher"
  (`plan-review/runs/2026-12-30T20-06-11-736Z-implementation-7/`); extends
  [ADR-007](ADR-007-earbuilder-image-and-web-server.md) (the image),
  [ADR-010](ADR-010-media-toolchain-and-source-data.md) (the image's
  toolchain) and [ADR-011](ADR-011-authoring-and-assessment-agents.md) (Codex
  as the drafting agent)
- Decision owner: settled during planning; no owner question was needed

## Context

Earbuilder's image had no `codex` on the PATH. `builder/agents.py` runs
`codex exec` (`VOCAB_CODEX`, default `codex`) to draft exercises, and
`launcher/earbuilder codex` runs `codex` in the container; both failed. The run
of the authoring command's item started on 29 Dec 2026 stopped blocked at its
tool check, naming `codex` among the missing programs. Interloq's reviewer uses
its own copy under `/opt/interloq/node_modules/@openai/codex` (0.155.1 on
30 Dec 2026), which is not on the PATH. The Codex login survives a recreate on
the `~/.codex` volume; only the program was missing. Tools belong in
`container/Dockerfile`, never installed by hand.

## Options

- **Where:** in the shared `claude-code-base`, which Interloq's own
  development container also uses and which Earbuilder does not change, or in
  Earbuilder's `container/Dockerfile`, which Earbuilder owns.
- **How:** the npm package `@openai/codex` with an exact pin, a version range,
  or `latest`. The base image already carries Node and npm. A range or
  `latest` makes the build depend on when it runs.
- **Version:** track Interloq's reviewer copy permanently, or match it now and
  change the pin as an ordinary change later.

## Decision

- Codex is installed in `container/Dockerfile`, as root, by
  `npm install -g @openai/codex@0.155.1`, an exact pin for a reproducible
  build. `claude-code-base` is not changed.
- 0.155.1 matches Interloq's reviewer copy on 30 Dec 2026, so that one version
  reads the shared `~/.codex` login and configuration. Later versions need not
  track Interloq's copy.
- The build ends with `codex --version` run as the node user, which fails the
  build if the user who runs the authoring command and the launcher cannot find
  Codex. `builder/scaffold/check_toolchain.py` lists `codex` among the
  executables it requires after a rebuild.

## Consequences

- A Codex upgrade is a change to the pin and a rebuild on the host
  (`earbuilder build`, then replace the container).
- The image build downloads from the npm registry.
- No new login is needed after a rebuild: it stays on the `~/.codex` volume.
- `docker build` cannot run inside the container, so the build itself was not
  run when this was decided; the build-time check verifies it on the host.

## Evidence and review

Static tests in `builder/tests/image.py` (the Codex lines form a closed set and
are placed under `USER root` and after the final `USER node`) and
`builder/tests/toolchain.py` (a missing `codex` is reported). Revisit when the
drafting agent changes or Codex needs another installation method.
