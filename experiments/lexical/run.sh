#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sha256sum --check inputs.sha256
runghc -i../slice Test.hs
ghc -i../slice -i../unseen -outputdir /tmp/lexical-ghc -o /tmp/lexical-apply Apply.hs
python3 study.py
python3 composition.py
python3 evaluate.py
python3 pack.py
python3 verify.py
python3 metrics.py
