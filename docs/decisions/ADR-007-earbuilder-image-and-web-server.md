# ADR-007: Earbuilder's own image and Interloq's web server in the launcher

- Status: accepted
- Date: 2026-12-27
- Related requirements / questions: Interloq refinement "Build Earbuilder's
  own image and start Interloq's web server from the launcher", decisions Q1
  and Q2, recorded in that run's `requirements.md`
  (`plan-review/runs/2026-12-27T19-34-46-493Z-implementation-2/`); extends
  [ADR-006](ADR-006-earbuilder-launcher.md)
- Decision owner: the user (product owner) for Q1 and Q2; the rest are
  defaults settled without asking, marked below

## Context

The launcher of ADR-006 created the container from `claude-code-base`, which
is shared with Interloq's own development container and must not change for
Earbuilder. `container/Dockerfile` builds Earbuilder's image on top of it,
with `ghc` and `python3-pil` for `make -C builder test`. A container the
launcher created ran only `bash`, so after a recreate Interloq's web server
(port 8090 in the container, published at `127.0.0.1:8091`) was not running
until someone started it by hand.

## Options

- For an existing container from another image: stop with an error, recreate
  it automatically, or warn and carry on. Recreating would stop the web server
  and any agent in it.
- For the web server: a separate `web` command only, or every command that
  uses the container also starts it.
- For how the server is started: `docker exec --detach` (assumed by the
  requirements), or one ordinary exec running a locked, acknowledged script.

## Decision

- **Image** (default settled without asking): the local tag
  `interloq-earbuilder`, never pushed, set as `IMAGE_NAME` next to
  `CONTAINER_NAME`. The container definition names it; nothing else in the
  definition changes. `earbuilder build` runs
  `docker build --tag interloq-earbuilder <checkout>/container`, without
  `--pull`, only when asked for; it never touches the container or the web
  server. With no container and no image, the launcher refuses to create one
  and says to run `earbuilder build` first.
- **Q1 (the user's decision): warn, then run the command.** When the container
  exists and is used, its image ID (`{{.Image}}`) is compared with the ID
  tagged `interloq-earbuilder`. If they differ, or the tag is missing, a
  warning on stderr names the images and gives the steps (`earbuilder build`
  first when the image is missing; then, once no agent is working,
  `docker stop`, `docker rm`, `earbuilder start`). The command then continues.
  The warning repeats on every command. A mismatched `/workspace` mount still
  stops the launcher with status 1, with no image warning.
- **Q2 (the user's decision):** `start`, `shell`, `run`, `codex` and the new
  `web` make sure the container is running and then start Interloq's web
  server (`node /opt/interloq/src/web.ts`) in the background unless it is
  already running, which is reported on stderr. Its output goes to
  `/workspace/scratch/interloq-web.log` (default settled without asking).
  `start` and `web` exit 1 when the start fails; `shell`, `run` and `codex`
  report it and still run their program (from the requirements).
- **Start mechanism** (settled during planning, departing from the assumed
  `docker exec --detach`): one ordinary
  `docker exec --user node --workdir /workspace` with the container's
  environment runs a one-line script. It holds an `flock` on
  `/tmp/interloq-web.lock`, looks for the exact command line in `/proc`
  (exit 3 if found), starts the server with `setsid` in the background, and
  checks after 1 second that it is alive. Reason: a detached exec cannot
  report whether the server came up, and a separate check before it would let
  two overlapping commands start two servers.

## Consequences

- The bats tests cover the commands against the fake `docker`, and the start
  script against the local `/proc`, with `sleep` standing in for the server.
- The real build, the real image comparison, the server answering at
  `http://127.0.0.1:8091/` and surviving a closed terminal can be checked only
  on the host; `launcher/README.md` lists the exact commands and marks them
  unverified.
- A server crash after the first second shows only in the log.
- That `web.ts` listens on 8090 by default is an assumption.

## Evidence and review

Revisit if the image is published to a registry, if the web server gets its
own supervisor in the image, or if the launcher should recreate a container
itself.
