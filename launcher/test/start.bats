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
    " [claude-code-base] [bash]"
}

@test "first start creates the container from the user's definition" {
  export FAKE_DOCKER_STATE=absent
  run "$LAUNCHER" start
  [ "$status" -eq 0 ]
  [ "$(actions)" = "$(expected_run_line "$REPO_ROOT")" ]
  [[ $(actions) != *"[--rm]"* ]]
  run ! grep -q test-token-value-not-for-files "$FAKE_DOCKER_LOG"
  run ! grep -q test-token-value-not-for-files "$LAUNCHER"
}

@test "a stopped container is started, not recreated" {
  export FAKE_DOCKER_WORKSPACE_SOURCE="$REPO_ROOT"
  for state in exited created; do
    : > "$FAKE_DOCKER_LOG"
    FAKE_DOCKER_STATE=$state run "$LAUNCHER" start
    [ "$status" -eq 0 ]
    [ "$(actions)" = "docker [start] [interloq-earbuilder]" ]
  done
}

@test "a running container is reused and nothing is done" {
  export FAKE_DOCKER_STATE=running FAKE_DOCKER_WORKSPACE_SOURCE="$REPO_ROOT"
  run "$LAUNCHER" start
  [ "$status" -eq 0 ]
  [ -z "$(actions)" ]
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
  export FAKE_DOCKER_STATE=running FAKE_DOCKER_WORKSPACE_SOURCE="$BATS_TEST_TMPDIR/link"
  run "$LAUNCHER" start
  [ "$status" -eq 0 ]
  [ -z "$(actions)" ]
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
