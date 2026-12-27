#!/usr/bin/env bats
load helper

@test "build runs docker build on this checkout's container directory, from anywhere, and nothing else" {
  cd /
  run "$LAUNCHER" build
  [ "$status" -eq 0 ]
  [ "$(cat "$FAKE_DOCKER_LOG")" = "docker [build] [--tag] [interloq-earbuilder] [$REPO_ROOT/container]" ]
}

@test "build's exit status is docker's" {
  export FAKE_DOCKER_BUILD_STATUS=3
  run "$LAUNCHER" build
  [ "$status" -eq 3 ]
}

@test "build leaves an existing container from another image alone" {
  export FAKE_DOCKER_STATE=running FAKE_DOCKER_WORKSPACE_SOURCE="$REPO_ROOT" \
    FAKE_DOCKER_CONTAINER_IMAGE_ID=sha256:base
  run "$LAUNCHER" build
  [ "$(cat "$FAKE_DOCKER_LOG")" = "docker [build] [--tag] [interloq-earbuilder] [$REPO_ROOT/container]" ]
  [[ $output != *"docker rm"* ]]
}
