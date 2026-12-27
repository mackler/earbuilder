#!/usr/bin/env bats
load helper

# The docker run line the launcher must produce for checkout $1.
expected_run_line() {
  printf '%s' \
    "docker [run] [--detach] [-it] [--init]" \
    " [--name] [interloq-earbuilder]" \
    " [--user] [node]" \
    " [--workdir] [/workspace]" \
    " [--publish] [127.0.0.1:8091:8090]" \
    " [--mount] [type=bind,src=$1,dst=/workspace]" \
    " [--mount] [type=bind,src=$HOME/work/interloq,dst=/opt/interloq,readonly]" \
    " [--mount] [type=volume,src=plan-review-dev_claude-config,dst=/home/node/.claude]" \
    " [--mount] [type=volume,src=iou-notes-codex_codex-config,dst=/home/node/.codex]" \
    " [--mount] [type=bind,src=$HOME/.config/agent-guidance/programming.md,dst=/home/node/.claude/CLAUDE.md,readonly]" \
    " [--mount] [type=bind,src=$HOME/.config/agent-guidance/programming.md,dst=/home/node/.codex/AGENTS.md,readonly]" \
    " [--env] [INTERLOQ_GITHUB_TOKEN]" \
    " [interloq-earbuilder] [bash]"
}

@test "first start creates the container from the user's definition" {
  export FAKE_DOCKER_STATE=absent
  run "$LAUNCHER" start
  [ "$status" -eq 0 ]
  [ "$(actions)" = "$(expected_run_line "$REPO_ROOT")"$'\n'"$WEB_START" ]
  [[ $(actions) != *"[--rm]"* ]]
  run ! grep -q test-token-value-not-for-files "$FAKE_DOCKER_LOG"
  run ! grep -q test-token-value-not-for-files "$LAUNCHER"
}

@test "with the image not built, a missing container is not created" {
  export FAKE_DOCKER_STATE=absent FAKE_DOCKER_IMAGE_ID=absent
  run "$LAUNCHER" start
  [ "$status" -eq 1 ]
  [[ $output == *"earbuilder build"* ]]
  [ -z "$(actions)" ]
}

@test "a stopped container is started, not recreated" {
  export FAKE_DOCKER_WORKSPACE_SOURCE="$REPO_ROOT"
  for state in exited created; do
    : > "$FAKE_DOCKER_LOG"
    FAKE_DOCKER_STATE=$state run "$LAUNCHER" start
    [ "$status" -eq 0 ]
    [ "$(actions)" = "docker [start] [interloq-earbuilder]"$'\n'"$WEB_START" ]
  done
}

@test "a running container is reused and only the web server is checked" {
  export FAKE_DOCKER_STATE=running FAKE_DOCKER_WORKSPACE_SOURCE="$REPO_ROOT" FAKE_DOCKER_WEB=running
  run "$LAUNCHER" start
  [ "$status" -eq 0 ]
  [ "$(actions)" = "$WEB_START" ]
  [[ $output == *"already running"* ]]
}

@test "a mismatched /workspace mount is reported and nothing is done" {
  export FAKE_DOCKER_WORKSPACE_SOURCE="/elsewhere/other checkout"
  for state in running exited; do
    : > "$FAKE_DOCKER_LOG"
    FAKE_DOCKER_STATE=$state run "$LAUNCHER" start
    [ "$status" -eq 1 ]
    [[ $output == *"/elsewhere/other checkout"* ]]
    [[ $output == *"$REPO_ROOT"* ]]
    [ -z "$(actions)" ]
  done
}

@test "an unsupported status takes no action" {
  export FAKE_DOCKER_STATE=paused FAKE_DOCKER_WORKSPACE_SOURCE="$REPO_ROOT"
  run "$LAUNCHER" start
  [ "$status" -ne 0 ]
  [ -z "$(actions)" ]
}

@test "invoked through a symlink outside the project, it mounts the checkout" {
  ln -s "$LAUNCHER" "$BATS_TEST_TMPDIR/eb"
  export FAKE_DOCKER_STATE=absent
  cd /
  run "$BATS_TEST_TMPDIR/eb" start
  [ "$status" -eq 0 ]
  [[ $(actions) == "docker [run] "*"[type=bind,src=$REPO_ROOT,dst=/workspace]"* ]]
}

@test "a mount through a symlink to the same checkout is not a mismatch" {
  ln -s "$REPO_ROOT" "$BATS_TEST_TMPDIR/link"
  export FAKE_DOCKER_STATE=running FAKE_DOCKER_WORKSPACE_SOURCE="$BATS_TEST_TMPDIR/link" FAKE_DOCKER_WEB=running
  run "$LAUNCHER" start
  [ "$status" -eq 0 ]
  [ "$(actions)" = "$WEB_START" ]
  [[ $output == *"already running"* ]]
  grep -q '^docker \[container\] \[inspect\]' "$FAKE_DOCKER_LOG"
}

@test "a container without a /workspace mount is a mismatch, even run from the checkout" {
  export FAKE_DOCKER_STATE=running FAKE_DOCKER_WORKSPACE_SOURCE=""
  cd "$REPO_ROOT"
  run "$LAUNCHER" start
  [ "$status" -eq 1 ]
  [[ $output == *"$REPO_ROOT"* ]]
  [ -z "$(actions)" ]
}

from_base_image() {
  export FAKE_DOCKER_WORKSPACE_SOURCE="$REPO_ROOT" \
    FAKE_DOCKER_CONTAINER_IMAGE_ID=sha256:base FAKE_DOCKER_CONTAINER_IMAGE_REF=claude-code-base
}

@test "a container from another image is reported and left alone" {
  from_base_image
  for state in running exited; do
    : > "$FAKE_DOCKER_LOG"
    FAKE_DOCKER_STATE=$state run "$LAUNCHER" start
    [ "$status" -eq 0 ]
    [[ $output == *claude-code-base* ]]
    [[ $output == *sha256:base* ]]
    [[ $output == *sha256:earbuilder* ]]
    [[ $output == *"docker rm interloq-earbuilder"* ]]
    run ! grep -q -e '\[stop\]' -e '\[rm\]' "$FAKE_DOCKER_LOG"
  done
  grep -q '^docker \[start\] \[interloq-earbuilder\]$' "$FAKE_DOCKER_LOG"
}

@test "the image warning repeats on every command" {
  from_base_image
  export FAKE_DOCKER_STATE=running
  run "$LAUNCHER" start
  [[ $output == *"docker rm interloq-earbuilder"* ]]
  run "$LAUNCHER" start
  [[ $output == *"docker rm interloq-earbuilder"* ]]
}

@test "an existing container with the image not built gets the build-first warning" {
  from_base_image
  export FAKE_DOCKER_STATE=running FAKE_DOCKER_IMAGE_ID=absent
  run "$LAUNCHER" start
  [ "$status" -eq 0 ]
  [[ $output == *"has not been built yet"* ]]
  [[ $output == *"earbuilder build"* ]]
  run ! grep -q -e '\[stop\]' -e '\[rm\]' "$FAKE_DOCKER_LOG"
}

@test "a mismatched mount still stops the launcher, with no image warning" {
  export FAKE_DOCKER_STATE=running FAKE_DOCKER_WORKSPACE_SOURCE=/elsewhere \
    FAKE_DOCKER_CONTAINER_IMAGE_ID=sha256:base
  run "$LAUNCHER" start
  [ "$status" -eq 1 ]
  [[ $output != *"docker rm"* ]]
  [ -z "$(actions)" ]
}

@test "a current image gives no warning" {
  export FAKE_DOCKER_STATE=running FAKE_DOCKER_WORKSPACE_SOURCE="$REPO_ROOT"
  run "$LAUNCHER" start
  [ "$status" -eq 0 ]
  [[ $output != *"docker rm"* ]]
}

@test "start starts the web server in a running container" {
  export FAKE_DOCKER_STATE=running FAKE_DOCKER_WORKSPACE_SOURCE="$REPO_ROOT"
  run "$LAUNCHER" start
  [ "$status" -eq 0 ]
  [ "$(actions)" = "$WEB_START" ]
  [[ $output == *"Started Interloq's web server"* ]]
  [[ $output == *"http://127.0.0.1:8091/"* ]]
}

@test "start leaves a running web server alone" {
  export FAKE_DOCKER_STATE=running FAKE_DOCKER_WORKSPACE_SOURCE="$REPO_ROOT" FAKE_DOCKER_WEB=running
  run "$LAUNCHER" start
  [ "$status" -eq 0 ]
  [[ $output == *"web server is already running"* ]]
}

@test "start exits 1 when the web server cannot be started" {
  export FAKE_DOCKER_STATE=running FAKE_DOCKER_WORKSPACE_SOURCE="$REPO_ROOT" FAKE_DOCKER_WEB=failing
  run "$LAUNCHER" start
  [ "$status" -eq 1 ]
  [[ $output == *"Could not start"* ]]
}
