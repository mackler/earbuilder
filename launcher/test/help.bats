#!/usr/bin/env bats
load helper

@test "--help names every command with its one-line help" {
  run "$LAUNCHER" --help
  [ "$status" -eq 0 ]
  local build_re="build[[:space:]]+Build Earbuilder's image from container/Dockerfile"
  [[ $output =~ $build_re ]]
  [[ $output =~ start[[:space:]]+Start\ or\ resume\ the\ container\ in\ the\ background ]]
  [[ $output =~ shell[[:space:]]+Open\ Bash\ in\ /workspace ]]
  [[ $output =~ run[[:space:]]+Run\ Claude\ Code\ in\ /workspace ]]
  [[ $output =~ codex[[:space:]]+Run\ Codex\ in\ /workspace ]]
  local web_re="web[[:space:]]+Start Interloq's web server in the container"
  [[ $output =~ $web_re ]]
}

@test "run --help mentions Claude Code, /workspace and unchanged arguments" {
  run "$LAUNCHER" run --help
  [ "$status" -eq 0 ]
  [[ $output == *"Claude Code"* ]]
  [[ $output == *"/workspace"* ]]
  [[ $output == *"passed to claude unchanged"* ]]
}

@test "codex --help mentions Codex and /workspace" {
  run "$LAUNCHER" codex --help
  [ "$status" -eq 0 ]
  [[ $output == *"Codex"* ]]
  [[ $output == *"/workspace"* ]]
}

@test "start --help says a running container is reused and a stopped one started, not recreated" {
  run "$LAUNCHER" start --help
  [ "$status" -eq 0 ]
  local text
  text="$(tr -s '[:space:]' ' ' <<< "$output")"
  [[ $text == *"running container is reused"* ]]
  [[ $text == *"stopped one is started, not recreated"* ]]
  [[ $text == *"starts Interloq's web server in the background"* ]]
}

@test "build --help says it never touches the container" {
  run "$LAUNCHER" build --help
  [ "$status" -eq 0 ]
  local text
  text="$(tr -s '[:space:]' ' ' <<< "$output")"
  [[ $text == *"docker build"* ]]
  [[ $text == *"container/Dockerfile"* ]]
  [[ $text == *"never touches the container"* ]]
}

@test "web --help names the port, the background and the log" {
  run "$LAUNCHER" web --help
  [ "$status" -eq 0 ]
  local text
  text="$(tr -s '[:space:]' ' ' <<< "$output")"
  [[ $text == *"http://127.0.0.1:8091/"* ]]
  [[ $text == *"in the background"* ]]
  [[ $text == *"/workspace/scratch/interloq-web.log"* ]]
}

@test "--help says commands start the web server" {
  run "$LAUNCHER" --help
  [ "$status" -eq 0 ]
  local text
  text="$(tr -s '[:space:]' ' ' <<< "$output")"
  [[ $text == *"starts Interloq's web server"* ]]
}
