# Reproduce the feasibility pilots

Run from the repository root on UTF-8 GNU/Linux. The upstream research inputs belong to the Slovak National Corpus and UD Slovak-SNK contributors respectively. Keep the inputs local. The UD release and any adaptations carry CC BY-SA 4.0. The contrast generator prints exploratory substitutions in published sentences, marking each by source ID and change. Retain author credits and license with any permitted export. Consult the upstream repository README and license for full credits.

```sh
curl -fL https://korpus.sk/wp-content/uploads/uploaded/documents/databases/morfologicka_databaza/ma-2015-02-05.txt.xz -o /tmp/vocab-ma.xz
curl -fL https://raw.githubusercontent.com/UniversalDependencies/UD_Slovak-SNK/r2.15/sk_snk-ud-dev.conllu -o /tmp/vocab-ud215.conllu
sha256sum /tmp/vocab-ma.xz /tmp/vocab-ud215.conllu
cd experiments/feasibility
python3 coverage.py /tmp/vocab-ma.xz /tmp/vocab-ud215.conllu > /tmp/vocab-coverage.jsonl
diff coverage.jsonl /tmp/vocab-coverage.jsonl
python3 contrasts.py /tmp/vocab-ud215.conllu
python3 validation.py | diff signals.txt -
python3 recovery.py
runghc Probe.hs /tmp/vocab-ud215.conllu
rustc probe.rs -o /tmp/vocab-rs && /tmp/vocab-rs /tmp/vocab-ud215.conllu
scala-cli --power run --offline --server=false --scala 3.5.1 --workspace /tmp/vocab-scala Probe.scala -- /tmp/vocab-ud215.conllu
python3 render.py 145 /tmp/vocab-A.mp3
python3 render.py 170 /tmp/vocab-B.mp3
```

Expected input hashes in command order are 1367796465abb0262019fb2c112d33ed45584efd3e8fc989a93dbd4efb388753 and f3b4d37ac0c4baf08758aaa590f914c9dfbe3afbaa55b1a46c20caf52e11c2d4. A different hash requires a new results record. Scala offline mode requires the cached compiler and JVM. Local versions were GHC 9.4.8, process 1.6.18.0, Python 3.13.5, rustc 1.87.0, Scala CLI 1.5.4, SQLite CLI 3.46.1, eSpeak NG 1.52.0 and FFmpeg 7.1.6 on x86-64 Ryzen 7 5700U. Review heldout.tsv separately from development. Group variants before splitting. Keep held-out feedback out of prompt development and retire families after inspecting their evaluation errors.

## Closeout probes

Run from experiments/feasibility after checking the two input hashes above. The surface ledger counts lemma–surface pairs across every morphological row, independent of sense. The I-04 case probe covers adjacent preposition/noun pairs only. Family replay prints local source text and marked adaptations from UD Slovak-SNK r2.15, CC BY-SA 4.0. Published authorship and contributor information are in that release. These are review candidates.

```sh
python3 surface_coverage.py /tmp/vocab-ma.xz /tmp/vocab-ud215.conllu | diff surface-coverage.tsv -
python3 government.py /tmp/vocab-ma.xz | diff government.txt -
python3 trace_family.py /tmp/vocab-ud215.conllu
```

**Update 2026-12-28: current paths.** The source data now lives in the checkout's `data/` directory, fetched and checksum-verified with `builder/source_data.py fetch`. Run the snippet in [`builder/README.md` § Replaying older experiments](../../builder/README.md#replaying-older-experiments) first; it recreates the `/tmp` links to `data/` and points `/tmp/vocab-piper-env` at the image's Python and `piper` command. Do not run this block's download and environment-creation commands (`curl ... -o /tmp/...`, `uv venv`, `uv pip install`) that target the linked names: the morphology `curl` download to `/tmp/vocab-ma.xz` and the UD `curl` download to `/tmp/vocab-ud215.conllu`. A download would write unverified bytes through the link into `data/`, and the `uv` commands would rebuild the retired Piper environment by hand. Run the remaining commands unchanged, from their documented directories. Other `/tmp` inputs and the output directories in this file keep their historical meaning; the text above records the commands as they were run.
