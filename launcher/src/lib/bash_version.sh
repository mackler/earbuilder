## bash_version_supported MAJOR MINOR: succeeds when Bash MAJOR.MINOR is 4.4 or
## later; otherwise says so on stderr and fails. The launcher needs 4.4 for
## mapfile -d and for expanding an empty array under set -u.
bash_version_supported() {
  local major=$1 minor=$2
  if ((major > 4 || (major == 4 && minor >= 4))); then
    return 0
  fi
  echo "earbuilder requires Bash 4.4 or later; this is Bash $major.$minor." >&2
  return 1
}
