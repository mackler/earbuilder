# Source selection experiment

Start with the [study report](../../docs/experiments/linguistic-source-acquisition-results.md), [frozen protocol](protocol.md) and [source and permissions register](permissions.md). For a blind listening review open listening/index.html before any keys. These are candidate and failure demonstrations.

## Reproduction

Use the six pinned files listed in inputs.sha256, the prior repository study assets and a UTF-8 GNU/Linux shell. From this directory run the commands below. The weekly Tatoeba export changes. Keep the original snapshot for exact replay; a hash mismatch is a new experiment. The bundled inventory preserves the relevant original target occurrences even if the public weekly snapshot expires. No restricted primary-source texts are included.

```sh
curl -fL https://downloads.tatoeba.org/exports/per_language/slk/slk_sentences_detailed.tsv.bz2 -o /tmp/slk_sentences_detailed.tsv.bz2
curl -fL https://raw.githubusercontent.com/jwijffels/udpipe.models.ud.2.5/master/inst/udpipe-ud-2.5-191206/slovak-snk-ud-2.5-191206.udpipe -o /tmp/source-sk.udpipe
sha256sum -c inputs.sha256
UV_CACHE_DIR=/tmp/source-uv-cache uv venv /tmp/source-nlp
UV_CACHE_DIR=/tmp/source-uv-cache uv pip install --python /tmp/source-nlp/bin/python ufal.udpipe==1.4.0.1
python3 sample.py
python3 retrieve.py
/tmp/source-nlp/bin/python annotate.py
/tmp/source-nlp/bin/python patterns.py
/tmp/source-nlp/bin/python features.py
/tmp/source-nlp/bin/python paradigm-audit.py
python3 generate.py
python3 measure.py
python3 scene.py
/tmp/vocab-piper-env/bin/python media.py
python3 verify.py
```

Generation was interactive Codex with the approved prior exercise criteria, one proposal or abstention per nominated anchor. generate.py replays those recorded responses. The evaluator received blind.json only, derived answers, persisted them in elicited.json, then opened keys.json and evaluated both variants against source fidelity, grammar, answerability, target necessity and distractor validity. judged.json retains its reasons in Slovak. The independent register assessor received register-blind.json only; keys retain the source of each item. No human label or provider token accounting is available. Re-evaluation need not give identical outputs.

## Credits

Tatoeba contributors named per sentence in inventory.json, under [CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/); original at https://tatoeba.org/en/sentences/show/ followed by integer ID. UD Slovak-SNK r2.15 contributors Katarína Gajdošová, Mária Šimková and Daniel Zeman, [CC BY-SA 4.0](https://github.com/UniversalDependencies/UD_Slovak-SNK/tree/r2.15). Retain attribution and distinguish original text from model questions, mutations, generated dialogues, diagrams and synthesized audio. Wiktionary sense examples and collocations via Kaikki carry original English Wiktionary contributors' attribution; refer to the Slovak section of the named headword. The UDPipe model is used locally for noncommercial research. Model weights are not distributed. No third-party original audio or illustrations were copied.

The first attempt to stage the new files in the shared repository failed because its .git directory is mounted read-only. A separate Git bundle in scratch/source-selection-study.bundle preserves the scoped study under the original relative paths. It does not change the shared mainline. Earlier project datasets, scripts and voice assets referenced by the replay instructions are prerequisites supplied by the existing workspace.

The visual listening extension uses a text-free original diagram. Personal research only for the noncommercial parser model. In media.py the previous study's rendering code is reused, including PCM assembly, the three-second pause and MP3 decoding checks. Run /tmp/source-nlp/bin/python on-demand.py to repeat the warm-model timing probe. Corpus dumps and temporary dependencies are outside production code.

**Update 2026-12-28: current paths.** The source data now lives in the checkout's `data/` directory, fetched and checksum-verified with `builder/source_data.py fetch`. Run the snippet in [`builder/README.md` § Replaying older experiments](../../builder/README.md#replaying-older-experiments) first; it recreates the `/tmp` links to `data/` and points `/tmp/vocab-piper-env` at the image's Python and `piper` command. Still run the Tatoeba download to `/tmp/slk_sentences_detailed.tsv.bz2`, the UDPipe model download to `/tmp/source-sk.udpipe`, and the two `uv` commands that create `/tmp/source-nlp` with `ufal.udpipe`; the snippet and the image provide none of these. Run the remaining commands unchanged, from their documented directories. Other `/tmp` inputs and the output directories in this file keep their historical meaning; the text above records the commands as they were run.
