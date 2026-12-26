#!/usr/bin/env bash
set -eu
# Compare the generated evidence while leaving human review records separate.
for part in attempts items scope blind masked solver masked-solver results; do
  cmp "$1/$part.json" "$2/$part.json"
done
