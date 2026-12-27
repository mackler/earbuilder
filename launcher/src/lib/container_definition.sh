## The Earbuilder container's definition. To change a mount, the image or the
## port, edit this file and regenerate the launcher (make -C launcher generate).

CONTAINER_NAME=interloq-earbuilder

## Earbuilder's own image: a local tag made by earbuilder build from
## container/Dockerfile, never pushed.
IMAGE_NAME=interloq-earbuilder

## container_definition CHECKOUT HOME: every argument after 'docker run', each
## followed by a NUL; read them with mapfile -d '' -t.
##
## Transcribed from the user's own docker run command (27 Dec 2026), with four
## deliberate differences: --rm is dropped, so a stopped container can be resumed
## rather than recreated; --detach is added, so start runs it in the background;
## src="$PWD" becomes the resolved checkout; the image is Earbuilder's own
## ($IMAGE_NAME) instead of claude-code-base. -it is kept, because the container's
## main process is bash, which would exit at once without a terminal and input.
## The tracker token is passed by name only; its value is never written here.
container_definition() {
  local checkout=$1 home=$2
  printf '%s\0' \
    --detach \
    -it \
    --init \
    --name "$CONTAINER_NAME" \
    --user node \
    --workdir /workspace \
    --publish 127.0.0.1:8091:8090 \
    --mount "type=bind,src=$checkout,dst=/workspace" \
    --mount "type=bind,src=$home/work/interloq,dst=/opt/interloq,readonly" \
    --mount type=volume,src=plan-review-dev_claude-config,dst=/home/node/.claude \
    --mount type=volume,src=iou-notes-codex_codex-config,dst=/home/node/.codex \
    --mount "type=bind,src=$home/.config/agent-guidance/programming.md,dst=/home/node/.claude/CLAUDE.md,readonly" \
    --mount "type=bind,src=$home/.config/agent-guidance/programming.md,dst=/home/node/.codex/AGENTS.md,readonly" \
    --env INTERLOQ_GITHUB_TOKEN \
    "$IMAGE_NAME" bash
}
