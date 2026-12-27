#!/usr/bin/env bats
# image_warning decides from its arguments alone; reading the IDs is the
# caller's job (report_image).
load helper

setup() {
  REPO_ROOT="$(cd "$BATS_TEST_DIRNAME/../.." && pwd -P)"
  source "$REPO_ROOT/launcher/src/lib/container_definition.sh"
  source "$REPO_ROOT/launcher/src/lib/checkout.sh"
  source "$REPO_ROOT/launcher/src/lib/container.sh"
}

@test "equal IDs give no warning" {
  [ -z "$(image_warning claude-code-base sha256:a sha256:a)" ]
}

@test "a different image names both images and the steps" {
  run image_warning claude-code-base sha256:base sha256:new
  [ "$status" -eq 0 ]
  [[ $output == *claude-code-base*sha256:base*"interloq-earbuilder (sha256:new)"*"docker stop interloq-earbuilder"*"docker rm interloq-earbuilder"*"earbuilder start"* ]]
}

@test "an unbuilt image says so and puts build first" {
  run image_warning claude-code-base sha256:base ''
  [ "$status" -eq 0 ]
  [[ $output == *"has not been built yet"* ]]
  [[ $output == *earbuilder\ build*docker\ stop*docker\ rm*earbuilder\ start* ]]
}
