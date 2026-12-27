#!/usr/bin/env bats
# The web server's start script, run against this machine's real /proc, with
# sleep standing in for the server. Each test has its own command line, so it
# never counts or kills another test's processes.
load helper

setup() {
  REPO_ROOT="$(cd "$BATS_TEST_DIRNAME/../.." && pwd -P)"
  source "$REPO_ROOT/launcher/src/lib/web_server.sh"
  CMD="sleep 3600.$$$RANDOM"
  LOG="$BATS_TEST_TMPDIR/scratch/web.log"
  LOCK="$BATS_TEST_TMPDIR/web.lock"
  SETTLE=0.3
}

# The PIDs of the processes whose command line is exactly $CMD.
pids() {
  local f
  for f in /proc/[0-9]*/cmdline; do
    if [[ $(tr '\0' ' ' 2>/dev/null < "$f") == "$CMD " ]]; then
      f=${f#/proc/}
      echo "${f%/cmdline}"
    fi
  done
}

count() {
  pids | wc -l
}

teardown() {
  local pid
  for pid in $(pids); do kill "$pid" 2>/dev/null || true; done
}

script() {
  web_server_script "$CMD" "$LOG" "$LOCK" "$SETTLE"
}

@test "the script starts the command in the background and reports it" {
  run bash -c "$(script)"
  [ "$status" -eq 0 ]
  [ "$(count)" -eq 1 ]
  [ -d "$BATS_TEST_TMPDIR/scratch" ]
}

@test "the script leaves a running command alone" {
  run bash -c "$(script)"
  [ "$status" -eq 0 ]
  run bash -c "$(script)"
  [ "$status" -eq 3 ]
  [ "$(count)" -eq 1 ]
}

@test "two overlapping invocations start exactly one server" {
  local s a b sa=0 sb=0
  s="$(script)"
  bash -c "$s" & a=$!
  bash -c "$s" & b=$!
  wait "$a" || sa=$?
  wait "$b" || sb=$?
  [ "$(count)" -eq 1 ]
  [ "$(printf '%s\n' "$sa" "$sb" | sort | tr '\n' ' ')" = '0 3 ' ]
}

@test "a command that exits at once is reported as a failed start" {
  CMD="true exits-at-once-$$-$RANDOM"
  run bash -c "$(script)"
  [ "$status" -eq 1 ]
}

@test "a log that cannot be written is reported as a failed start" {
  touch "$BATS_TEST_TMPDIR/file"
  LOG="$BATS_TEST_TMPDIR/file/web.log"
  run bash -c "$(script)"
  [ "$status" -eq 1 ]
  [ "$(count)" -eq 0 ]
}

@test "the script is one line" {
  [ "$(web_server_script | wc -l)" -le 1 ]
  [[ $(web_server_script) == *"node /opt/interloq/src/web.ts"* ]]
  [[ $(web_server_script) == *"/workspace/scratch/interloq-web.log"* ]]
}
