# Earbuilder's container image: Interloq's claude-code-base (Claude Code, Node, Python 3, make,
# bats, bashly) plus what Earbuilder's suite needs: GHC for builder/, and Pillow for
# builder/tests/visual_practice.py. The user, working directory and command are the base image's.
FROM claude-code-base
USER root
RUN apt-get update \
 && apt-get install -y --no-install-recommends ghc python3-pil \
 && rm -rf /var/lib/apt/lists/*
USER node
