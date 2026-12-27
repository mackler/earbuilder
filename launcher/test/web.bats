#!/usr/bin/env bats
load helper

running_here() {
  export FAKE_DOCKER_STATE=running FAKE_DOCKER_WORKSPACE_SOURCE="$REPO_ROOT"
}

@test "web starts the server when it is not running" {
  running_here
  run "$LAUNCHER" web
  [ "$status" -eq 0 ]
  [ "$(actions)" = "$WEB_START" ]
  [[ $output == *"Started Interloq's web server"* ]]
  [[ $output == *"http://127.0.0.1:8091/"* ]]
  [[ $output == *"/workspace/scratch/interloq-web.log"* ]]
}

@test "web leaves a running server alone" {
  running_here
  export FAKE_DOCKER_WEB=running
  run "$LAUNCHER" web
  [ "$status" -eq 0 ]
  [ "$(actions)" = "$WEB_START" ]
  [[ $output == *"web server is already running"* ]]
}

@test "web starts a stopped container first" {
  export FAKE_DOCKER_STATE=exited FAKE_DOCKER_WORKSPACE_SOURCE="$REPO_ROOT"
  run "$LAUNCHER" web
  [ "$status" -eq 0 ]
  [ "$(actions)" = "docker [start] [interloq-earbuilder]"$'\n'"$WEB_START" ]
}

@test "web creates a missing container first" {
  export FAKE_DOCKER_STATE=absent
  run "$LAUNCHER" web
  [ "$status" -eq 0 ]
  [[ $(actions | sed -n 1p) == "docker [run] "* ]]
  [ "$(actions | sed -n 2p)" = "$WEB_START" ]
  [ "$(actions | wc -l)" -eq 2 ]
}

@test "web does nothing in a container that mounts another checkout" {
  export FAKE_DOCKER_STATE=running FAKE_DOCKER_WORKSPACE_SOURCE=/elsewhere
  run "$LAUNCHER" web
  [ "$status" -eq 1 ]
  run ! grep -q '\[exec\]' "$FAKE_DOCKER_LOG"
}

@test "a failed start is reported and web exits 1" {
  running_here
  export FAKE_DOCKER_WEB=failing
  run "$LAUNCHER" web
  [ "$status" -eq 1 ]
  [[ $output == *"Could not start Interloq's web server"* ]]
}

@test "the token's value is never passed" {
  running_here
  run "$LAUNCHER" web
  run ! grep -q test-token-value-not-for-files "$FAKE_DOCKER_LOG"
}
