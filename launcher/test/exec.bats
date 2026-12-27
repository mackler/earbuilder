#!/usr/bin/env bats
load helper

# bats has no terminal, so no exec line carries [--tty].
EXEC_PREFIX="docker [exec] [--interactive] [--workdir] [/workspace] [interloq-earbuilder]"

# The last recorded action.
last_action() {
  actions | tail -n 1
}

running_here() {
  export FAKE_DOCKER_STATE=running FAKE_DOCKER_WORKSPACE_SOURCE="$REPO_ROOT" FAKE_DOCKER_WEB=running
}

@test "shell opens bash in /workspace" {
  running_here
  run "$LAUNCHER" shell
  [ "$status" -eq 0 ]
  [ "$(actions)" = "$WEB_START"$'\n'"$EXEC_PREFIX [bash]" ]
}

@test "shell starts a stopped container first" {
  export FAKE_DOCKER_STATE=exited FAKE_DOCKER_WORKSPACE_SOURCE="$REPO_ROOT"
  run "$LAUNCHER" shell
  [ "$status" -eq 0 ]
  [ "$(actions)" = "docker [start] [interloq-earbuilder]"$'\n'"$WEB_START"$'\n'"$EXEC_PREFIX [bash]" ]
}

@test "shell creates a missing container first" {
  export FAKE_DOCKER_STATE=absent
  run "$LAUNCHER" shell
  [ "$status" -eq 0 ]
  [[ $(actions | sed -n 1p) == "docker [run] "* ]]
  [ "$(actions | sed -n 2p)" = "$WEB_START" ]
  [ "$(actions | sed -n 3p)" = "$EXEC_PREFIX [bash]" ]
  [ "$(actions | wc -l)" -eq 3 ]
}

@test "run forwards its arguments to claude with their boundaries" {
  running_here
  cd "$BATS_TEST_TMPDIR" && touch a b
  run "$LAUNCHER" run --model opus 'two words' '' '*'
  [ "$status" -eq 0 ]
  [ "$(last_action)" = "$EXEC_PREFIX [claude] [--model] [opus] [two words] [] [*]" ]
}

@test "codex forwards its arguments to codex with their boundaries" {
  running_here
  cd "$BATS_TEST_TMPDIR" && touch a b
  run "$LAUNCHER" codex --model opus 'two words' '' '*'
  [ "$status" -eq 0 ]
  [ "$(last_action)" = "$EXEC_PREFIX [codex] [--model] [opus] [two words] [] [*]" ]
}

@test "run with no arguments starts claude alone" {
  running_here
  run "$LAUNCHER" run
  [ "$status" -eq 0 ]
  [ "$(last_action)" = "$EXEC_PREFIX [claude]" ]
}

@test "run and codex do nothing in a container that mounts another checkout" {
  export FAKE_DOCKER_STATE=running FAKE_DOCKER_WORKSPACE_SOURCE=/elsewhere
  for command in run codex; do
    : > "$FAKE_DOCKER_LOG"
    run "$LAUNCHER" "$command" --model opus
    [ "$status" -eq 1 ]
    [ -z "$(actions)" ]
  done
}

@test "the program's exit status is the launcher's" {
  running_here
  export FAKE_DOCKER_EXEC_STATUS=7
  run "$LAUNCHER" run -p hi
  [ "$status" -eq 7 ]
}

@test "joined flags reach claude and codex unsplit" {
  running_here
  run "$LAUNCHER" run --model=opus
  [ "$(last_action)" = "$EXEC_PREFIX [claude] [--model=opus]" ]
  run "$LAUNCHER" codex --model=opus
  [ "$(last_action)" = "$EXEC_PREFIX [codex] [--model=opus]" ]
}

@test "combined short flags reach claude and codex uncombined" {
  running_here
  run "$LAUNCHER" run -vv
  [ "$(last_action)" = "$EXEC_PREFIX [claude] [-vv]" ]
  run "$LAUNCHER" codex -vv
  [ "$(last_action)" = "$EXEC_PREFIX [codex] [-vv]" ]
}

@test "an internal -- reaches claude and codex" {
  running_here
  run "$LAUNCHER" run -p -- '-x'
  [ "$(last_action)" = "$EXEC_PREFIX [claude] [-p] [--] [-x]" ]
  run "$LAUNCHER" codex exec -- '-prompt'
  [ "$(last_action)" = "$EXEC_PREFIX [codex] [exec] [--] [-prompt]" ]
}

@test "with the image not built, the requested command still runs" {
  running_here
  export FAKE_DOCKER_IMAGE_ID=absent
  run "$LAUNCHER" shell
  [ "$status" -eq 0 ]
  [ "$(last_action)" = "$EXEC_PREFIX [bash]" ]
  [[ $output == *"earbuilder build"* ]]
}

@test "the image warning keeps run's stdout clean" {
  running_here
  export FAKE_DOCKER_CONTAINER_IMAGE_ID=sha256:base
  run --separate-stderr "$LAUNCHER" run -p hi
  [ -z "$output" ]
  [[ $stderr == *"docker rm interloq-earbuilder"* ]]
}

@test "shell, run and codex start the web server before the program" {
  running_here
  export FAKE_DOCKER_WEB=stopped
  local command program
  for command in shell:bash run:claude codex:codex; do
    program=${command#*:}
    : > "$FAKE_DOCKER_LOG"
    run "$LAUNCHER" "${command%%:*}"
    [ "$status" -eq 0 ]
    [ "$(actions)" = "$WEB_START"$'\n'"$EXEC_PREFIX [$program]" ]
    [[ $output == *"Started Interloq's web server"* ]]
  done
}

@test "a failed web server start does not stop the program" {
  running_here
  export FAKE_DOCKER_WEB=failing
  run "$LAUNCHER" run -p hi
  [ "$status" -eq 0 ]
  [ "$(last_action)" = "$EXEC_PREFIX [claude] [-p] [hi]" ]
  [[ $output == *"Could not start"* ]]
}

@test "the web server's messages keep codex's stdout clean" {
  running_here
  export FAKE_DOCKER_WEB=stopped
  run --separate-stderr "$LAUNCHER" codex
  [ -z "$output" ]
  [[ $stderr == *"http://127.0.0.1:8091/"* ]]
}
