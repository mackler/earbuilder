# The launcher refuses a Bash older than 4.4 (it needs mapfile -d and empty
# array expansion under set -u).
load helper

setup() {
  REPO_ROOT="$(cd "$BATS_TEST_DIRNAME/../.." && pwd -P)"
  LAUNCHER="$REPO_ROOT/launcher/earbuilder"
  source "$REPO_ROOT/launcher/src/lib/bash_version.sh"
}

@test "a Bash older than 4.4 is refused with a clear message" {
  for version in "4 3" "4 2" "3 2"; do
    run bash_version_supported $version
    [ "$status" -eq 1 ]
    [[ $output == *"requires Bash 4.4 or later"* ]]
    [[ $output == *"${version/ /.}"* ]]
  done
}

@test "Bash 4.4 and later are accepted silently" {
  for version in "4 4" "5 0" "5 2"; do
    run bash_version_supported $version
    [ "$status" -eq 0 ]
    [ -z "$output" ]
  done
}

@test "the launcher checks the version before resolving the checkout" {
  body="$(sed -n '/^initialize() {/,/^}/p' "$LAUNCHER")"
  check_line="$(grep -n 'bash_version_supported "${BASH_VERSINFO\[0\]}" "${BASH_VERSINFO\[1\]}"' <<<"$body" | cut -d: -f1)"
  checkout_line="$(grep -n 'CHECKOUT=' <<<"$body" | head -1 | cut -d: -f1)"
  [ -n "$check_line" ]
  [ -n "$checkout_line" ]
  [ "$check_line" -lt "$checkout_line" ]
}
