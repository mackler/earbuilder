## Builds Earbuilder's image from container/ in this checkout; Docker's output
## and exit status are the launcher's. It never touches the container.
exec docker build --tag "$IMAGE_NAME" "$CHECKOUT/container"
