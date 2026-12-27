## Container state and the action every command takes before it runs anything.

## container_status: "<status> <host source of /workspace>" of the container,
## or nothing (and a non-zero exit) when it does not exist.
container_status() {
  docker container inspect \
    --format '{{.State.Status}} {{range .Mounts}}{{if eq .Destination "/workspace"}}{{.Source}}{{end}}{{end}}' \
    "$CONTAINER_NAME" 2>/dev/null
}

## built_image_id: the ID of the image tagged $IMAGE_NAME, or nothing (and a
## non-zero exit) when it has not been built.
built_image_id() {
  docker image inspect --format '{{.Id}}' "$IMAGE_NAME" 2>/dev/null
}

## image_warning CONTAINER_IMAGE_REF CONTAINER_IMAGE_ID BUILT_IMAGE_ID: the
## warning about a container whose image is not the one build last made, or
## nothing when the IDs are equal. An empty BUILT_IMAGE_ID means the image has
## not been built. Decides from its arguments alone and always succeeds.
image_warning() {
  local ref=$1 cid=$2 bid=$3
  if [[ $cid == "$bid" ]]; then
    return 0
  fi
  if [[ -z $bid ]]; then
    printf '%s\n' \
      "Earbuilder's image $IMAGE_NAME has not been built yet; $CONTAINER_NAME was created from $ref ($cid)." \
      "To apply it, run earbuilder build, then, once no agent is working in the container:"
  else
    printf '%s\n' \
      "$CONTAINER_NAME was created from $ref ($cid), not from Earbuilder's image $IMAGE_NAME ($bid)." \
      "To apply the new image, once no agent is working in the container, run:"
  fi
  printf '  %s\n' "docker stop $CONTAINER_NAME" "docker rm $CONTAINER_NAME" "earbuilder start"
}

## container_image: "<image ID> <image reference>" the container was created
## from, or nothing (and a non-zero exit) when it does not exist.
container_image() {
  docker container inspect --format '{{.Image}} {{.Config.Image}}' "$CONTAINER_NAME" 2>/dev/null
}

## report_image: warns on stderr when the existing container was not created
## from the image build last made. It never stops or removes the container.
report_image() {
  local line cid ref bid
  line=$(container_image) || return 0
  read -r cid ref <<< "$line"
  bid=$(built_image_id) || true
  image_warning "$ref" "$cid" "$bid" >&2
}

## next_action STATUS SOURCE CHECKOUT: what to do about a container in STATUS
## whose /workspace comes from SOURCE: create, start, none, mismatch or
## unsupported. An empty STATUS means there is no container. SOURCE must
## already be physical (symlinks resolved): the comparison is of strings only.
next_action() {
  local status=$1 source=$2 checkout=$3
  if [[ -z $status ]]; then
    echo create
    return
  fi
  case $status in
    running | exited | created) ;;
    *)
      echo unsupported
      return
      ;;
  esac
  if [[ $source != "$checkout" ]]; then
    echo mismatch
  elif [[ $status == running ]]; then
    echo none
  else
    echo start
  fi
}

## ensure_container_running: makes sure the container is running. A running
## container is left alone and a stopped one is started; neither is ever
## recreated, stopped or restarted. A container that mounts another checkout at
## /workspace, or is in any other state, stops the launcher before any action.
## Messages go to stderr, so the output of run and codex stays clean.
ensure_container_running() {
  local state status="" source="" physical
  local -a definition
  if state=$(container_status); then
    status=${state%% *}
    source=${state#* }
  fi
  physical=$(physical_path "$source")
  case $(next_action "$status" "$physical" "$CHECKOUT") in
    create)
      ## Without this check docker run would try to pull a tag that is never
      ## published; the image is built only when asked for.
      if ! built_image_id >/dev/null; then
        echo "Earbuilder's image $IMAGE_NAME has not been built; run earbuilder build first. Nothing was done." >&2
        exit 1
      fi
      mapfile -d '' -t definition < <(container_definition "$CHECKOUT" "$HOME")
      docker run "${definition[@]}" >/dev/null
      echo "Created $CONTAINER_NAME" >&2
      ;;
    start)
      docker start "$CONTAINER_NAME" >/dev/null
      echo "Started $CONTAINER_NAME" >&2
      report_image
      ;;
    none)
      echo "$CONTAINER_NAME is already running" >&2
      report_image
      ;;
    mismatch)
      echo "$CONTAINER_NAME mounts $source at /workspace, but this launcher belongs to $CHECKOUT; nothing was done." >&2
      exit 1
      ;;
    unsupported)
      echo "$CONTAINER_NAME is $status; nothing was done." >&2
      exit 1
      ;;
  esac
}

## exec_in_workspace PROGRAM [ARGS...]: replaces the launcher with PROGRAM run in
## /workspace in the container, so PROGRAM's exit status is the launcher's.
## --tty is added only when standard input and output are terminals, so piped
## or scripted use works.
exec_in_workspace() {
  local -a tty=()
  if [[ -t 0 && -t 1 ]]; then tty=(--tty); fi
  exec docker exec --interactive "${tty[@]}" --workdir /workspace "$CONTAINER_NAME" "$@"
}

## exec_forwarding PROGRAM: exec_in_workspace PROGRAM with the words typed after
## the command's name, exactly as given. Bashly's other_args would lose a
## literal --; command_line_args is the command line Bashly saved before
## parsing, and its first word is the command's name, since the launcher has
## no global options.
exec_forwarding() {
  exec_in_workspace "$1" "${command_line_args[@]:1}"
}
