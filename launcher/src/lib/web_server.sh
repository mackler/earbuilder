## Interloq's web server in the container: how it is started and checked.

WEB_SERVER_COMMAND='node /opt/interloq/src/web.ts'
WEB_SERVER_LOG=/workspace/scratch/interloq-web.log
WEB_SERVER_LOCK=/tmp/interloq-web.lock
WEB_SERVER_SETTLE=1
WEB_SERVER_URL=http://127.0.0.1:8091/

## web_server_script [CMD [LOG [LOCK [SETTLE]]]]: one line of Bash that starts
## CMD in the background, in a session of its own, with its output appended to
## LOG, unless a process whose command line is exactly CMD is already running.
## It holds an flock on LOCK throughout, so overlapping invocations start one
## server, and after SETTLE seconds checks that the server is still alive.
## Exit status: 0 started, 3 already running, anything else a failed start.
## The process is found by its exact command line in /proc rather than with
## pgrep, which may be missing from the image and would match the script itself.
web_server_script() {
  local cmd=${1:-$WEB_SERVER_COMMAND} log=${2:-$WEB_SERVER_LOG}
  local lock=${3:-$WEB_SERVER_LOCK} settle=${4:-$WEB_SERVER_SETTLE}
  local -a words
  local line words_q dir_q log_q lock_q settle_q
  read -r -a words <<< "$cmd"
  printf -v line '%q' "$cmd "
  printf -v words_q ' %q' "${words[@]}"
  printf -v dir_q '%q' "$(dirname "$log")"
  printf -v log_q '%q' "$log"
  printf -v lock_q '%q' "$lock"
  printf -v settle_q '%q' "$settle"
  printf '%s' \
    "running() { for f in /proc/[0-9]*/cmdline; do [[ \$(tr '\\0' ' ' 2>/dev/null < \"\$f\") == $line ]] && return 0; done; return 1; }; " \
    "exec 9>>$lock_q || exit 1; flock -w 30 9 || exit 1; " \
    "running && exit 3; " \
    "mkdir -p $dir_q || exit 1; " \
    "setsid$words_q >> $log_q 2>&1 < /dev/null 9>&- & " \
    "sleep $settle_q; running || exit 1; exit 0"
}

## ensure_web_server_running: starts Interloq's web server in the container
## unless it is already running, as user node in /workspace with the container's
## environment. Messages go to stderr. Returns 1 if the start failed.
ensure_web_server_running() {
  local status=0
  docker exec --user node --workdir /workspace "$CONTAINER_NAME" \
    bash -c "$(web_server_script)" >&2 || status=$?
  case $status in
    0)
      echo "Started Interloq's web server at $WEB_SERVER_URL; its output goes to $WEB_SERVER_LOG" >&2
      ;;
    3)
      echo "Interloq's web server is already running at $WEB_SERVER_URL" >&2
      ;;
    *)
      echo "Could not start Interloq's web server in $CONTAINER_NAME; see $WEB_SERVER_LOG" >&2
      return 1
      ;;
  esac
}
