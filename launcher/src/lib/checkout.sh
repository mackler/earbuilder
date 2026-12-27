## checkout_from_launcher LAUNCHER_PATH: the physical path of the checkout that
## holds the launcher at LAUNCHER_PATH (the launcher lives in <checkout>/launcher/).
checkout_from_launcher() {
  (cd "$(dirname "$1")/.." && pwd -P)
}

## physical_path PATH: PATH with symlinks resolved when it is a directory on this
## machine, otherwise PATH as given. An empty PATH stays empty.
physical_path() {
  [[ -n $1 ]] && (cd "$1" 2>/dev/null && pwd -P) || printf '%s\n' "$1"
}
