# Shared setup for the launcher's bats tests.
bats_require_minimum_version 1.5.0

setup() {
  REPO_ROOT="$(cd "$BATS_TEST_DIRNAME/../.." && pwd -P)"
  LAUNCHER="$REPO_ROOT/launcher/earbuilder"
  FAKE_DOCKER_LOG="$BATS_TEST_TMPDIR/docker.log"
  : > "$FAKE_DOCKER_LOG"
  export FAKE_DOCKER_LOG
  PATH="$BATS_TEST_DIRNAME/bin:$PATH"
  HOME="$BATS_TEST_TMPDIR/home"
  mkdir -p "$HOME"
  export PATH HOME
  export INTERLOQ_GITHUB_TOKEN=test-token-value-not-for-files
  unset FAKE_DOCKER_STATE FAKE_DOCKER_WORKSPACE_SOURCE FAKE_DOCKER_EXEC_STATUS
}

# The recorded docker calls other than the state inspection.
actions() {
  grep -v '^docker \[container\] \[inspect\]' "$FAKE_DOCKER_LOG" || true
}
