# ADR-010: Media toolchain in Earbuilder's image and source data in the checkout

- Status: accepted
- Date: 2026-12-28
- Related requirements / questions: Interloq refinement "Give the Earbuilder
  image the media toolchain and keep source data outside /tmp", decision Q1,
  recorded in that run's `requirements.md`
  (`plan-review/runs/2026-12-28T19-55-20-832Z-implementation-4/`); extends
  [ADR-007](ADR-007-earbuilder-image-and-web-server.md)
- Decision owner: the user (product owner) for Q1; the rest are defaults
  stated in the requirements or settled during planning, marked below

## Context

Producing learning material needs speech synthesis, mastering and MP3
assembly (ffmpeg, NumPy, SciPy, SoundFile, ONNX Runtime, ONNX and Piper), which
the image of ADR-007 did not carry. The source data and models (the Slovak
Morphological Database, the Kaikki extract, the UD Slovak-SNK r2.15 splits, the
Piper Lili voice and the Piper environment) lived under `/tmp` and were lost
when the container was recreated. Only the checkout and the two credential
volumes survive a recreate. Tools belong in `container/Dockerfile`, never
installed by hand. No paid dependency or new external service is allowed.

## Options

- **Browser-check tools (Q1):** leave them out, or include Chromium,
  chromedriver and Selenium so the optional real-browser checks can run in the
  container. The owner chose to include them, run by hand.
- **Python packages:** a separate virtual environment, or Debian packages
  first with pinned pip packages in the system Python. The system Python keeps
  every existing `python3` invocation working and needs one interpreter.
- **Data location:** a credential volume, or a gitignored directory in the
  checkout. The volumes hold credentials; the checkout is already persistent.
- **Experiment programs:** rewrite the frozen scripts to read `data/`, or keep
  them and link their historical `/tmp` names to `data/`. Rewriting changes the
  evidence they record (`experiments/lexical/study.py` writes `/tmp`-keyed
  source hashes into `evidence/run.json`; the `inputs.sha256` files list `/tmp`
  paths).

## Decision

- **Q1 (owner):** the image installs Chromium, chromedriver and Selenium from
  Debian. `browser_smoke.py`, `interface_smoke.py`, `word_smoke.py` and
  `audition_smoke.py` stay optional and are run by hand; the required suite
  `make -C builder test` does not change.
- **Debian first (requirements default):** ffmpeg, NumPy, SciPy, SoundFile and
  ONNX come from Debian trixie (SoundFile 0.13.1, ONNX 1.17.0). `piper-tts` and
  `onnxruntime` are pinned in `container/python-requirements.txt` with their
  licences and installed into the system Python. `/tmp/vocab-piper-env` is
  retired. A build-time import check fails the build if the packages cannot
  be used together (planning).
- **Data directory (requirements default):** downloaded data, models and
  voices live in the gitignored `data/` at the checkout root; an absolute
  `EARBUILDER_DATA` overrides it (the variable name was settled in planning).
  `builder/source-data.json` records each source's URL, version, SHA-256,
  licence and provenance, taken from the repository's own download records.
- **Fetching (requirements default, planning details):**
  `builder/source_data.py fetch` skips a file whose checksum matches and never
  re-pins the manifest; a changed upstream file is a `mismatch` for the owner
  to accept or reject, because accepting it is a provenance decision.
- **Regulus (planning):** `builder/scaffold/fetch_regulus.py` fetches into
  `data/regulus/` and writes a completion marker recording every installed
  file's digest, since only the four graph files have upstream fingerprints.
  The marker is checked against a file inventory pinned in the code for the
  revision, so the skip stays network-free.
- **Toolchain check (planning):** `builder/scaffold/check_toolchain.py`
  confirms the tools after a rebuild and never skips. It stays outside the
  suite, because Interloq runs the suite in a container that is not rebuilt
  until the owner acts on the host, and Q1 keeps the suite unchanged.
- **Frozen experiments (planning):** the experiment scripts and their checksum
  and evidence files are not changed. A snippet in `builder/README.md` links
  their historical `/tmp` names to `data/` and the retired Piper environment to
  the image's Python and `piper` command. Their write-ups carry a dated note:
  do not run the old downloads to the linked names, which would write
  unverified bytes through the links into `data/`, or the `uv` commands that
  rebuild the Piper environment by hand; still run every other setup command.

## Consequences

- The real image build and a successful toolchain check need the owner on the
  host: `earbuilder build`, then replace the container and run
  `check_toolchain.py` (see `builder/README.md` § Rebuilding the image).
- Kaikki's URL is unversioned; its extract will eventually produce a mismatch.
- The morphology database's licence tension (research use only, with AGPLv3,
  CC BY-SA 4.0 and GFDL 1.3 listed) remains open.
- Replaying an older experiment needs the snippet re-run after each recreate.

## Evidence and review

Network-free unit and command-line tests: `builder/tests/fetching.py`,
`builder/tests/image.py` and `builder/tests/toolchain.py`. Revisit when the
base image leaves trixie, when an upstream source changes, or when the
morphology licence is clarified.
