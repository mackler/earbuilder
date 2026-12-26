#!/usr/bin/env bash
set -eu
if [ "$#" -ne 3 ]; then
    echo "Usage: run.sh PINNED_UD_PARTITION MORPHOLOGY_XZ NEW_OUTPUT_DIR" >&2
    exit 2
fi
corpus=$(realpath "$1")
morphology=$(realpath "$2")
output=$(realpath -m "$3")
cd "$(dirname "$0")"
mkdir -p "$(dirname "$output")"
mkdir "$output"
python3 generate.py "$corpus" "$morphology" "$output"
python3 verify.py "$output" "$corpus" "$morphology"
python3 solve.py "$output/blind.json" "$morphology" "$output/solver.json"
python3 solve.py "$output/masked.json" "$morphology" "$output/masked-solver.json"
python3 summarize.py "$output" "$corpus"
