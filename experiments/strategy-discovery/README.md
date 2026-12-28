# Strategy discovery research files

Open [review/index.html](review/index.html) for the 11-clip lexical listening sample before reading [review-key.json](review-key.json). Answer aloud during each three-second pause. Record the clip number, your actual response, any alternative interpretation, ease of hearing the target and whether a cue let you ignore the target. For independent linguistic review, use [blind.json](blind.json) and its pictures first, save responses under the opaque prompt IDs, then open [keys.json](keys.json), [sources.json](sources.json) and compare the two evaluators' records. The mixed [diagnostic player](listening/index.html) contains all four attempted new families, including disputed examples. The listening collection is for the owner's private use.

## Reproduce from this directory

The primary source is the pinned UD Slovak-SNK development file derived from the Slovak Dependency Treebank of Gajdošová, Šimková et al., converted by Daniel Zeman. The release specifies CC BY-SA 4.0. The corpus file named below should have SHA-256 f3b4d37ac0c4baf08758aaa590f914c9dfbe3afbaa55b1a46c20caf52e11c2d4. See [r2.15 source, credits and licence](https://github.com/UniversalDependencies/UD_Slovak-SNK/tree/r2.15). The adaptations preserve their source token IDs in sources.json; the eight diagrams are original.

```sh
curl -fL https://raw.githubusercontent.com/UniversalDependencies/UD_Slovak-SNK/r2.15/sk_snk-ud-dev.conllu -o /tmp/strategy-dev.conllu
sha256sum /tmp/strategy-dev.conllu
python3 sample.py
python3 construct.py
python3 probes.py
python3 audit.py
/tmp/vocab-piper-env/bin/python audio.py
python3 player.py
python3 verify-player.py
```

Python 3 with Pillow builds the drawings. Audio reuses local Piper 1.9.2, ONNX Runtime 1.32.0, sk_SK-lili-medium and FFmpeg 7.1.6. The paths and voice digest are recorded in the [dramatic pilot](../dramatic/README.md). The two prior lexical families' MP3s and images must be available under ../dramatic/listening for final assembly. Frozen elicitation and verdicts are study data; running the commands checks and reuses them rather than pretending to repeat human or model judgment. The author wrote the four constructions after retrieval. Replaying them does not demonstrate autonomous semantic inference.

For each drawn target see attempts.tsv and opportunities.json. For the two crossed designs the axis labels and keys in keys.json make the desired reversals and invariances explicit. The label “source” marks the target side of the strict contrast; the question may be a derivative. Compare the target-bearing sentence directly to sources.json. The diagnostic defect snapshots preserve an introduced semantic error even though the program misses it. In any future genuinely blind export replace filenames first, render all pictures, randomize item order and strip latent answer labels from metadata.

**Update 2026-12-28: current paths.** The source data now lives in the checkout's `data/` directory, fetched and checksum-verified with `builder/source_data.py fetch`. Run the snippet in [`builder/README.md` § Replaying older experiments](../../builder/README.md#replaying-older-experiments) first; it recreates the `/tmp` links to `data/` and points `/tmp/vocab-piper-env` at the image's Python and `piper` command. Do not run this block's download and environment-creation commands (`curl ... -o /tmp/...`, `uv venv`, `uv pip install`) that target the linked names: the UD `curl` download to `/tmp/strategy-dev.conllu`. A download would write unverified bytes through the link into `data/`, and the `uv` commands would rebuild the retired Piper environment by hand. Run the remaining commands unchanged, from their documented directories. Other `/tmp` inputs and the output directories in this file keep their historical meaning; the text above records the commands as they were run.
