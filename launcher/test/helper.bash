# Shared setup for the launcher's bats tests.
bats_require_minimum_version 1.5.0

setup() {
  REPO_ROOT="$(cd "$BATS_TEST_DIRNAME/../.." && pwd -P)"
  LAUNCHER="$REPO_ROOT/launcher/earbuilder"
  # The exact recorded line of the exec that starts Interloq's web server.
  WEB_START="$(source "$REPO_ROOT/launcher/src/lib/web_server.sh"
    printf 'docker [exec] [--user] [node] [--workdir] [/workspace] [interloq-earbuilder] [bash] [-c] [%s]' "$(web_server_script)")"
  FAKE_DOCKER_LOG="$BATS_TEST_TMPDIR/docker.log"
  : > "$FAKE_DOCKER_LOG"
  export FAKE_DOCKER_LOG
  PATH="$BATS_TEST_DIRNAME/bin:$PATH"
  HOME="$BATS_TEST_TMPDIR/home"
  mkdir -p "$HOME"
  export PATH HOME
  export INTERLOQ_GITHUB_TOKEN=test-token-value-not-for-files
  unset FAKE_DOCKER_STATE FAKE_DOCKER_WORKSPACE_SOURCE FAKE_DOCKER_EXEC_STATUS FAKE_DOCKER_IMAGE_ID \
    FAKE_DOCKER_CONTAINER_IMAGE_ID FAKE_DOCKER_CONTAINER_IMAGE_REF FAKE_DOCKER_BUILD_STATUS FAKE_DOCKER_WEB
}

# The recorded docker calls other than the read-only container and image
# inspections.
actions() {
  grep -v -e '^docker \[container\] \[inspect\]' -e '^docker \[image\] \[inspect\]' "$FAKE_DOCKER_LOG" || true
}
