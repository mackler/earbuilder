# Earbuilder's container image: Interloq's claude-code-base (Claude Code, Node, Python 3, make,
# bats, bashly) plus what Earbuilder needs: three groups installed by apt, one per line, and Codex from npm:
# - the suite: GHC for builder/, and Pillow for builder/tests/visual_practice.py;
# - media: ffmpeg, numpy, scipy, soundfile and onnx for speech synthesis, mastering and MP3
#   assembly (builder/scaffold/), and the pinned Piper and ONNX Runtime packages in
#   python-requirements.txt, installed into the system Python;
# - browser checks run by hand: Chromium, chromedriver (/usr/bin/chromedriver) and Selenium;
# - the drafting agent: Codex (@openai/codex), installed by npm and pinned to 0.155.1, the version
#   of Interloq's reviewer copy on 30 Dec 2026, so that one version reads the ~/.codex login; run by
#   builder/agents.py (codex exec, VOCAB_CODEX) and launcher/earbuilder codex. See ADR-012.
# The base image is Debian trixie (read from /etc/os-release), so soundfile and onnx come from
# Debian rather than pip: python3-soundfile 0.13.1, the tested version with the MP3 encoder, and
# python3-onnx 1.17.0 (Piper alignment was tested with 1.18.0; the import check below fails the
# build if Piper's alignment patch cannot load it).
# The user, working directory and command are the base image's.
FROM claude-code-base
USER root
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
    ghc python3-pil \
    ffmpeg python3-numpy python3-scipy python3-soundfile python3-onnx python3-pip \
    chromium chromium-driver python3-selenium \
 && rm -rf /var/lib/apt/lists/*
COPY python-requirements.txt /tmp/python-requirements.txt
RUN python3 -m pip install --no-cache-dir --break-system-packages -r /tmp/python-requirements.txt \
 && rm /tmp/python-requirements.txt
# Fail the build, not the first use, when the packages cannot be imported together.
RUN python3 -c "import numpy, scipy.signal, soundfile, onnx, onnxruntime, piper_tts.voice, piper_tts.patch_voice_with_alignment, selenium.webdriver" \
 && command -v piper
RUN npm install -g --no-fund --no-audit @openai/codex@0.155.1 && npm cache clean --force
USER node
# Fail the build if the node user, who runs the authoring command and the launcher, cannot run Codex.
RUN command -v codex && codex --version
