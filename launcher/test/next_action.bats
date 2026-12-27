# next_action decides from its arguments alone; resolving the mount source is
# the caller's job (ensure_container_running).
load helper

setup() {
  REPO_ROOT="$(cd "$BATS_TEST_DIRNAME/../.." && pwd -P)"
  source "$REPO_ROOT/launcher/src/lib/checkout.sh"
  source "$REPO_ROOT/launcher/src/lib/container.sh"
}

@test "next_action compares the source as given and resolves no symlink" {
  mkdir "$BATS_TEST_TMPDIR/real"
  ln -s "$BATS_TEST_TMPDIR/real" "$BATS_TEST_TMPDIR/link"
  run next_action running "$BATS_TEST_TMPDIR/link" "$BATS_TEST_TMPDIR/real"
  [ "$status" -eq 0 ]
  [ "$output" = mismatch ]
}

@test "next_action decision table" {
  [ "$(next_action running /a /a)" = none ]
  [ "$(next_action exited /a /a)" = start ]
  [ "$(next_action created /a /a)" = start ]
  [ "$(next_action paused /a /a)" = unsupported ]
  [ "$(next_action running /b /a)" = mismatch ]
  [ "$(next_action exited /b /a)" = mismatch ]
  [ "$(next_action "" "" /a)" = create ]
}
