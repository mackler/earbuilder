# Personal Slovak Vocabulary Builder

Open the [audio-only clinical deck](demo/clinical-deck/index.html) to try listening before reading the keys. Answer aloud during the pause. The [mixed deck](demo/mixed-deck/index.html) includes all 26 clinical and visual prompts. Its unit of review is a group of individually valid exercises. One example may admit a guess; an actual wrong prediction elsewhere in the group can expose it.

## Start a personal store

From the repository root, choose a private directory for records. Use a new directory for the worked examples. These commands print versioned or structured JSON. The CLI's default data directory is ~/.local/share/slovak-vocabulary.

```sh
app=./builder/vocab
store="$PWD/.personal-vocabulary"
"$app" --home "$store" init-demo
"$app" --home "$store" status
"$app" --home "$store" coverage noha
```

The initialization result lists the deck IDs. Each numbered exercise in the local player displays an opaque clip ID. Record a response after listening. Values for assessment are correct, incorrect, uncertain, not-understood and unassessed. Free-text notes can describe a guess, pronunciation concern or requested change. Add `--owner-review` to mark an exercise you personally inspected. A completion without an assessment remains distinct from an error.

```sh
"$app" --home "$store" learn DECK_ID CLIP_ID uncertain --answer 'U Milana.' --notes 'Needed a second hearing.'
"$app" --home "$store" progress DECK_ID
```

## Source data, models and voices

Downloaded source data, models and voices live in `data/` at the checkout root. The directory is gitignored and, unlike `/tmp`, survives a container recreate. Set `EARBUILDER_DATA` to an absolute path to use another directory; a relative value is refused. Each source has its own subdirectory: `morphology/`, `kaikki/`, `ud-slovak-snk-r2.15/`, `piper/` and `regulus/`.

```sh
python3 builder/source_data.py fetch
python3 builder/source_data.py list
python3 builder/source_data.py path ud-snk-dev
```

`fetch` downloads every source, or only the IDs given after it, and prints one JSON line per source. A file whose SHA-256 already matches is skipped without network access. A download whose checksum differs is reported as `mismatch`, leaves any existing file untouched and exits 1; the manifest is never re-pinned automatically, because accepting a new upstream snapshot (for example Kaikki's unversioned extract) is the owner's provenance decision. A source is reported as `failed`, with the error in its `detail`, when a cached file cannot be read or a file cannot be written or replaced; any existing file is left untouched, `fetch` goes on with the other sources and exits 1. `list` shows whether each file is present, missing, mismatched or `unreadable` (with the reason in `detail`), without network access. `path ID` prints a source's absolute path; `path regulus` prints the Regulus directory.

[source-data.json](source-data.json) is the record of each source's URL, version, checksum, licence and provenance:

| ID | File | Version | Licence | Provenance |
|---|---|---|---|---|
| `morphology` | `morphology/ma-2015-02-05.txt.xz` | download of 2015-02-05 | The publisher states research use only and lists AGPLv3, CC BY-SA 4.0 and GFDL 1.3; this tension awaits clarification. | [JÚĽŠ SAV](https://korpus.sk/en/corpora-and-databases/databases/morphology-database/) |
| `kaikki` | `kaikki/kaikki.org-dictionary-Slovak.jsonl` | postprocessed extract from the enwiktionary dump of 2026-10-01 (unversioned URL) | Wiktionary entries CC BY-SA/GFDL; embedded quotations may have other terms. | [Kaikki](https://kaikki.org/dictionary/Slovak/index.html) |
| `ud-snk-dev`, `ud-snk-test`, `ud-snk-train` | `ud-slovak-snk-r2.15/sk_snk-ud-{dev,test,train}.conllu` | r2.15 | CC BY-SA 4.0; Gajdošová, Šimková et al.; UD conversion Daniel Zeman. | [UD Slovak-SNK](https://github.com/UniversalDependencies/UD_Slovak-SNK/tree/r2.15) |
| `lili-model`, `lili-config` | `piper/sk_SK-lili-medium.onnx` and its `.json` configuration | piper-voices revision `6f75de497640247e030d7607ac2a5fe335b6f8e9` | The model card identifies a CC0 dataset and an English base-model lineage; verify the terms independently before distribution. | [Model card](https://huggingface.co/rhasspy/piper-voices/blob/6f75de497640247e030d7607ac2a5fe335b6f8e9/sk/sk_SK/lili/medium/MODEL_CARD) |

The Regulus voice (v5.2, revision `c0f0aadf7f67f6dc06e784477dabe6b566d8b0aa`, by mmmhusto, CC BY-SA 4.0, about 115 MiB) is fetched separately into `data/regulus/`:

```sh
python3 builder/scaffold/fetch_regulus.py
```

It writes a completion marker recording every installed file's digest and skips the download when the marker, the four pinned graph fingerprints and every recorded digest still match. The marker must list exactly the file inventory pinned for the revision in `fetch_regulus.py`; a damaged or incomplete marker leads to a fresh download. An upstream listing that differs from the pinned inventory is a `mismatch`. A download that leaves a file missing or unreadable, or a loader that cannot be read, decoded or written while it is patched, is reported as failed. A loader whose structure is unexpected (the `SessionOptions` line does not occur exactly once) still stops the fetch with an error, so that the owner can inspect the changed upstream file. In none of these cases is a marker written. A directory argument overrides the default. The renderers take the directory as their first argument, for example `python3 builder/scaffold/regulus_preview.py "$(python3 builder/source_data.py path regulus)"`.

Piper (`piper-tts`) and ONNX Runtime are pinned in [container/python-requirements.txt](../container/python-requirements.txt) and installed into the image's system Python, together with Debian's ffmpeg, NumPy, SciPy, SoundFile and ONNX. The separate Piper environment under `/tmp` is retired; `--piper-python /usr/bin/python3` and plain `python3` replace it.

### Rebuilding the image (on the host)

The image is built from `container/Dockerfile` on the host, not inside the container. After a change to it, the owner runs on the host:

```sh
earbuilder build
```

Then, once no agent is working in the container:

```sh
docker stop interloq-earbuilder
docker rm interloq-earbuilder
earbuilder start
```

Then, in the new container, before running the suite:

```sh
python3 builder/scaffold/check_toolchain.py
python3 builder/source_data.py fetch
python3 builder/scaffold/fetch_regulus.py
make -C builder test
```

`check_toolchain.py` prints `toolchain ok`, or lists each missing tool (`codex` among them), module or pinned version and exits 1. It is run by hand and is not part of `make -C builder test`.

### Replaying older experiments

The experiment programs and write-ups under `experiments/` and `docs/` are frozen research records and still name their inputs under `/tmp`. After each container recreate, and before replaying one of them, run this from anywhere inside the checkout. It fetches or verifies the data, then links the historical `/tmp` names to the files under `data/` and the retired Piper environment to the image's Python and `piper` command:

```sh
set -e
sd="$(git rev-parse --show-toplevel)/builder/source_data.py"
python3 "$sd" fetch
ln -sfn "$(python3 "$sd" path morphology)" /tmp/vocab-ma.xz
ln -sfn "$(python3 "$sd" path ud-snk-dev)" /tmp/vocab-ud215.conllu
ln -sfn "$(python3 "$sd" path ud-snk-dev)" /tmp/strategy-dev.conllu
ln -sfn "$(python3 "$sd" path ud-snk-test)" /tmp/vocab-ud215-test.conllu
ln -sfn "$(python3 "$sd" path ud-snk-train)" /tmp/vocab-ud215-train.conllu
ln -sfn "$(python3 "$sd" path kaikki)" /tmp/vocab-kaikki.jsonl
ln -sfn "$(python3 "$sd" path lili-model)" /tmp/sk_SK-lili-medium.onnx
ln -sfn "$(python3 "$sd" path lili-config)" /tmp/sk_SK-lili-medium.onnx.json
mkdir -p /tmp/vocab-piper-env/bin
ln -sfn /usr/bin/python3 /tmp/vocab-piper-env/bin/python
ln -sfn "$(command -v piper)" /tmp/vocab-piper-env/bin/piper
```

The links are lost on a recreate; re-running the snippet restores them in seconds, because the fetch skips files whose checksum matches. Slovak WordNet, Tatoeba, the UDPipe model and the dramatic PDFs are not in the manifest; fetch them as their write-ups describe. Never download to a linked name: a `curl -o` to one of these names writes through the link into `data/` and replaces the checksum-verified file with an unverified download, and `uv venv` or `uv pip install` for `/tmp/vocab-piper-env` would rebuild the retired environment by hand instead of using the image's pinned tools.

## Enter a new word with an intelligent agent

1. Load the local Slovak Morphological Database for your lemma. Inspect the spellings and original tags. Optionally run `senses noha "$(python3 builder/source_data.py path kaikki)"` for published sense IDs, glosses and dictionary example fragments. Use these fragments in a subsequent source search. Select the sense yourself or ask your agent to propose senses with dictionary evidence. The application does not invent a sense inventory. You may create a request without the data file and label an unknown feature explicitly.
2. Retrieve occurrences from local Slovak CoNLL-U or enter authorized published material. Use edition, locator, original wording and usage basis. For a screenplay, distinguish an original Slovak script from dubbing and captions. Only approved source categories are accepted. For ordinary text, import one complete utterance at a time. The fragment search finds query words in order, including intervening words.
3. Create a request. The output supplies the selected target, source IDs and texts, picture IDs, repair budget and proposal schema. `packet REQUEST_ID` refreshes source choices after additional retrieval. A default request permits four distinct submissions. `stop REQUEST_ID REASON` records an abstention. An infeasible target stays visible in coverage.
4. Give the packet to your local Codex session, together with the strategy and failure catalogues. Ask it to return a single proposal file. Give it only material authorized for that model context. Offline file interchange has no provider or API-key dependency.

```sh
"$app" --home "$store" inventory noha "$(python3 builder/source_data.py path morphology)"
"$app" --home "$store" retrieve "$(python3 builder/source_data.py path ud-snk-dev)" 'UD Slovak-SNK r2.15 dev' 'CC BY-SA 4.0; Gajdošová, Šimková et al.; UD conversion Daniel Zeman' noha nôh
"$app" --home "$store" search 'upchatie cievy'
"$app" --home "$store" request noha nôh 'dolná končatina človeka' NOUN SSfp2 > request.json
"$app" --home "$store" submit proposal.json
```

For manual entry use `import KIND EDITION LOCATOR "ORIGINAL TEXT" "USAGE BASIS"`. Allowed kinds are dictionary, corpus, textbook, course, radio-play, stage-play, screenplay, literature and journalism. `picture file.png` imports a metadata-stripped PNG and returns its private ID. The automatic retrieval adapter covers the local UD format. JÚĽŠ, SNK, Lingea, Krížom-krážom, slovake.eu and originally Slovak dramatic sources can also be cited through authorized manual entry.

Suggested authoring request:

> Read request.json and the two docs/research catalogues. Select one licensed source ID and preserve its occurrence, sense and construction. Return a version 1 proposal with a stable generator-context name. Include a purposeful target-free control. Specify the shortcut it should defeat, the participant mention/answer associations where applicable, and independent context axes. Record alternate acceptable spoken answers. If you cannot support both keys or reproduce the source construction, explain why and stop.

### Author one form with `author-form`

`author-form LEMMA FORM TAG` drives the whole authoring slice for one form, for example písať's infinitive:

```sh
"$app" --home "$store" author-form písať písať VIe+ --deadline-seconds 1140 --request-timeout 600
"$app" --home "$store" author-form písať písať VIe+ --replay-only --deadline-seconds 1140 --publish builder/demo/listening-paths
```

It reads the meanings from `<data dir>/senses/<lemma without diacritics>.json` (or `--senses FILE`), the paradigm from the morphology database (`--morphology`) and sentences from the UD Slovak-SNK splits (`--treebank`, repeatable), the meaning's dictionary examples and sentences imported with `import`. It fetches nothing: the JÚĽŠ dictionary and the SNK corpus forbid automated queries. Imported dictionary examples, which carry no meaning label, are offered to every meaning, as treebank sentences are; the drafter states the meaning and the assessors judge it. For each meaning (all, or each `--sense N`), Codex drafts a sequence from the candidates in ADR-008 order and repairs it at most twice from the mechanical gate and parse errors. Each group of a plan then needs two passing, independent Claude Code assessments. Codex and Claude Code receive only the word, its forms and tags, the meaning, the source sentences with their provenance and the drafts with their errors (ADR-011).

- **Budgets.** `--deadline-seconds N` sets a deadline for the command. The agent budget starts a request only if its timeout (`--request-timeout`, default 1200 s) ends before that deadline. `--replay-only` starts no request at all and uses only cached replies and stored records. Audio rendering has its own render budget, built from the same deadline and never from `--replay-only`. A Lili batch or a Regulus text after the first starts only within twice the longest one measured in the same command. A deferred request uses up no assessor attempt, so a postponed group never becomes falsely exhausted.
- **Exit status.** 0 whenever a report is produced, whatever the outcomes; exhaustion is a reported result. 1 for a stop: a missing or invalid senses file, a missing form or tag, unusable storage, a provider that cannot be started, or a failed render. The problem is printed on stderr as JSON.
- **Report.** Printed and saved as `STORE/reports/<lemma>-<form>-<tag>.json`. Its coverage holds one row per meaning, for the requested tag only. `meanings[]` gives each meaning's status (`admitted`, `awaiting-review`, `exhausted`, `not-admitted` or `uncovered`), basis (`verbatim`, `modified` or none), reason and groups. `produced` and `admitted` list the plans and admitted groups. `exhausted[]` lists every group whose three assessors were used up without two passes, with each assessor's reason; resolving it is your deliberate step. `remaining[]` lists every meaning or group not admitted. `deferred` says the agent budget held a request back. `unfinished[]` lists work whose last request failed without being deferred (a timeout, an exit status, a cache-write failure, or a reply, returned with exit status 0, that reports a listed provider error); a later run with requests enabled retries it. `renderDeferred` says publication waited for audio. `requests` counts the started Codex and Claude Code requests and the reused replies; `requestSeconds` gives the longest request of each provider in this command. `setAside[]` lists, per meaning, the imported sentences that carry neither a form of the word nor a collocate of the meaning: they are not sent to Codex, since imports may have been gathered for another word; re-importing or redrafting is your decision. The report shows no money or token figures.
- **Caching and records.** Replies are cached under `STORE/agent-cache`, assessments under `STORE/assessments` and each meaning's record under `STORE/authoring/<lemma>/<form>/sense-<n>.json`. A provider failure is kept in that record (`lastFailure`, `groupFailures`) until a retry succeeds, so a later `--replay-only` run still reports it. A Codex reply returned with exit status 0 that reports a listed provider error counts as a provider failure: it uses up no draft of the repair budget, is kept as `lastFailure` and is never cached, and a reply cached with one is not reused. The list is closed and matched exactly (`agents.PROVIDER_ERRORS`, currently `exceeded retry limit, last status: 429 Too Many Requests`). Every other shape or content fault of a draft still counts toward the three-draft freeze. A stored assessment failure, not a later deferral, supplies its group's reason in the report and the published coverage until a retry resolves it. A stored assessment failure belongs to its assessor. It is cleared once that assessor's assessment completes or is abandoned, so a later assessor's deferral never reports it.
- **Frozen records.** A meaning whose record holds a plan, an abstention or a final gate failure is never drafted again by `author-form`, even when new sentences are imported. Its stored reviews, exhaustion included, are replayed. Redrafting is your deliberate, separate step: `redraft LEMMA FORM SENSE` replaces the meaning's record with one that holds only its raised redraft generation (`redraftGeneration`), and the next `author-form` or `author-slice` run with requests enabled drafts the meaning afresh. Drafting cache keys include the generation when it is above 0, so no reply cached before the redraft is replayed, even for unchanged or restored sources. No cache entry is deleted; entries of earlier generations stay unused on disk. The command refuses a meaning without a record and a record that is not usable. A fresh draft identical to an earlier plan replays that plan's stored reviews, since assessments stay keyed by content. Deleting `sense-<n>.json` alone does not give a new draft: the reply cache and the assessment records are keyed by content, so unchanged sources rebuild the same prompt, replay the same draft and replay its stored reviews. To redraft every gate-failed meaning of a lemma:

  ```sh
  for record in "$store"/authoring/písať/*/sense-*.json; do
    grep -q '"kind": "gate-failed"' "$record" || continue
    sense=$(basename "$record" .json)
    "$app" --home "$store" redraft písať "$(basename "$(dirname "$record")")" "${sense#sense-}"
  done
  ```
- **Staged publication.** `--publish DECK` (with `--piper-python PY` and `--lili MODEL` for the Lili baseline) builds everything in `DECK/../.publish-<pid>`: the merged plans, the receipts of admitted groups, Lili audio (one plan per batch), Regulus audio synthesised separately at each speed and level-matched to the Lili file of the same text, the voice's complete-exercise files and `coverage.json`. Each published coverage row also refreshes the deck's rows of the same meaning and form for the analyses it lists in `sharedWith`: they share the form's outcome, so they take its status, reason and plan and keep their own tag. Rows of other meanings and forms are kept. The deck changes only once every render has succeeded and none was deferred. New media go in first, then the JSON files and `player.js`, and `bundle.js` last. A failed or deferred render leaves the deck unchanged. A rerun continues from the cached audio. Unfinished drafting or review does not hold publication back: such a meaning is published with its status and reason. A publication holds a lock on the deck directory from its first read through its commit, so a second publication to the same deck waits. Only the staging directories of processes that have ended are removed. A failure during the commit is reported as `publication interrupted during its commit`: the deck may be partly updated, and rerunning the same command completes it. A republished plan keeps its place in `sequences.json`. `sequence-refresh` and voice installation (`scaffold/install_voice.py`) hold the same deck lock from their first read through their last write, so each waits for a running publication and a publication waits for them. Voice installation keeps the recordings of texts that plans it does not cover share with plans it covers.
- **Learning progress across publication.** The bundle records the plan identities of the deck's earlier revisions (`lineage`) beside its own (`identity`). When no history is stored under the current revision, the player carries the history of the latest earlier revision over by plan name, preparation and group `reviewId`, and saves it under the current revision. A plan whose preparation changed, or a group whose `reviewId` changed, starts afresh. History stored under the legacy history key (`priorVersion`) is carried over after a publication too, because the bundle's `lineage` keeps that key with its plan identities. A saved assessment of a group that review no longer admits opens its plan's preparation instead, with the notice that review is pending. A saved decision of a group that review no longer admits, or one whose recommended next group review does not admit, also opens its plan's preparation with that notice. If the browser cannot store the carried-over history, the player keeps it for the visit and shows 'History could not be saved. Use Export learning history.' on a line of its own above the other notices until a save succeeds. The history stays under the earlier revision's key and is carried over again on the next visit.
- **`sequence-refresh DECK`** rebuilds a deck's `bundle.js`, `index.html` and `player.js` from its own `sequences.json`, `audio.json`, `reviews.json` and `coverage.json`. It is the build command for the shipped deck after a change to the player. Like every `--publish`, it brings the deck's coverage in line with the receipts in `reviews.json` (see 'Completed coverage in the deck').

Model review stays provisional. Your listening is the real check.

### Author a slice with `author-slice`

`author-slice LEMMA SLICE` authors every form of a slice of a word with one command, for example písať's present tense:

```sh
"$app" --home "$store" author-slice písať present --deadline-seconds 1140 --request-timeout 600
"$app" --home "$store" author-slice písať present --replay-only --deadline-seconds 1140 --publish builder/demo/listening-paths
```

The past-tense, imperative and transgressive forms are one slice, authored and published in the same way:

```sh
"$app" --home "$store" author-slice písať past-imperative-transgressive --deadline-seconds 1140 --request-timeout 600
"$app" --home "$store" author-slice písať past-imperative-transgressive --replay-only --deadline-seconds 1140 --publish builder/demo/listening-paths
```

Its options are `author-form`'s: `--sense N` (repeatable), `--senses`, `--morphology`, `--treebank` (repeatable), `--deadline-seconds`, `--request-timeout`, `--replay-only`, and `--publish DECK` with `--piper-python` and `--lili`. Each form is authored exactly as `author-form` authors it, with the same meanings, sources, gates, two independent assessments per group, records and caches.

- **Slices.** The set of slices is closed: `present` and `past-imperative-transgressive`. Forms are never invented: they are taken from the morphology database.
  - `present` holds the affirmative present-indicative forms, the SNK tags `VK…+`, in person and number order (1st, 2nd and 3rd singular, then plural). For písať these are píšem, píšeš, píše, píšeme, píšete and píšu.
  - `past-imperative-transgressive` holds the affirmative past-tense (l-participle, `VL…+`) forms in number, then gender, order; then the imperative (`VM…+`) forms in number, then person, order; then the transgressive (`VH…+`) forms. For písať these are písal, písala, písalo, písali, píš, píšme, píšte and píšuc.
  - Each spelling is authored once, under the first of its analyses; for example písal, which has six analyses, under `VLesai+`. Its reports are named by that tag.
  - An unknown slice is a stop (exit 1), as is a paradigm without any of the slice's forms: 'the morphology has no present-tense forms of …' or 'the morphology has no past-tense, imperative or transgressive forms of …'.
- **One deadline.** All forms share one agent budget, whose deadline counts from the command's start. A form that the deadline reaches is reported as deferred, and a rerun continues where the last run stopped.
- **Reports.** Each form's report is saved as `author-form` saves it, in `STORE/reports/<lemma>-<form>-<tag>.json`. The combined report is printed and saved as `STORE/reports/<lemma>-<slice>.json`. A form's coverage has one row per meaning and per analysis of the slice, all with the form's outcome; písal has six analyses. It has `forms[]`, with each form's meanings and their statuses; `produced`, the plan names of all forms in form order; and `admitted`, `exhausted`, `remaining`, `unfinished` and `setAside` over all forms, whose entries each carry their `form` and `tag`. It also has `deferred`, `renderDeferred`, `requests` (the Codex and Claude Code requests started by the whole command, the reused replies, and `per_form`), `requestSeconds` and `coverage`, which holds one list of meanings and every form's rows. It shows no money or token figures.
- **One staged publication.** With `--publish`, the command publishes once, after every form is authored. Publication is staged as for `author-form`: every form's plans, the receipts of their admitted groups, their audio and their coverage rows go in one commit. The deck therefore never shows half a slice. A deferred or failed render leaves the deck unchanged. The coverage rows of the lemma's other forms, such as the infinitive, are kept.
- **Word overview.** Select a form in the word page's form picker ('Practise another form or grammatical analysis') to see that form's coverage per meaning: its status and, where it is not admitted, the reason. Selecting any analysis of a shared spelling, such as písal under `VLescm+`, shows that analysis's coverage per meaning and links to the spelling's material.
- **Coverage of every form.** Below the selected form, the word page has a collapsed section, 'Coverage of every form', listing every analysis of the word per meaning in word order: the infinitive, the present tense, the past tense, the imperative, the transgressive, then any other form. Each line gives one of five statuses, with its reason for every status but the first: Admitted · ready to practise, Waiting for review, Not admitted by review, Not covered and Out of scope. A group whose three assessment sessions are used up shows as Waiting for review with the reason 'assessment session limit reached'. It stays so until Codex drafts its exercises again; no retry mechanism exists. The nested out-of-scope list gives the negated forms and the forms filed under separate headwords, such as the participles, each with its reason.
- **Completed coverage in the deck.** Every `--publish`, by `author-form` or `author-slice`, stores the paradigm's forms in word order (`units`) and its `outOfScope` forms in the deck's `coverage.json`. It completes every analysis and meaning the deck lacks: with the outcome of another analysis of the same spelling and meaning where there is one, else as 'not attempted'. Rerunning any slice's documented `--replay-only --publish` command completes the coverage of a deck published earlier. The deck's existing rows keep their place: a fresh row replaces the row of its analysis where that row stands, and each missing analysis is added within its meaning's rows. A repeated identical publication therefore writes the same `coverage.json`. Every deck finalization, `sequence-refresh` and every `--publish`, also brings the coverage in line with the receipts in `reviews.json`. When a receipt no longer admits its group, for example after an edit of a preparation step's text or contrast:
  - the plan's coverage rows change from admitted to 'Waiting for review', with the reason 'the review receipt no longer matches the material; two new assessments are needed';
  - their admitted levels are cut to the groups that still admit;
  - all analyses that share the plan change together;
  - `coverage.json` is rewritten only when its rows change, so a repeated refresh writes the same files;
  - new receipts that admit every group return the rows to admitted at the next refresh or publication.

  The word report (`word-report`) reads the store's records, not the deck, so it still shows the outcome review recorded in the store.
- **Nothing playable before review.** A plan that `author-form` or `author-slice` published offers no preparation and no assessment until one of its groups has passed two Claude Code assessments. Its section of the word page then says 'Waiting for review · nothing can be played until two independent assessments pass.'. The assessors judge every preparation sentence, the text and the contrast of each step. A changed step therefore invalidates the group's receipt. Once one group is admitted, the plan's preparation is playable and its other groups keep the notice that review is pending. The hand-made demo paths keep their earlier rule: their preparation is playable before review.

### Report the whole word with `word-report`

`word-report LEMMA` reports the learning material of every form of a word, from the records its slices left behind:

```sh
"$app" --home "$store" word-report písať
```

- **Options.** `--senses FILE` (default `<data dir>/senses/<lemma without diacritics>.json`) and `--morphology FILE` (default the source manifest's morphology database).
- **Lemma.** The lemma is read in NFC, so any canonically equivalent spelling of it, such as a decomposed `písať`, gives the same report, saved under the NFC name.
- **Exit status.** 0 with a report. 1 for a missing or invalid senses file, or for an unusable morphology database, form report, outcome snapshot or request log. A morphology file that is not an xz stream is unusable too. The problem, naming the file, is printed on stderr as JSON.
- **Report.** Printed and saved as `STORE/reports/<lemma>.json`. It has `lemma`, `url`, `edition` and `retrieved`; `slices[]`, the infinitive, `present`, `past-imperative-transgressive` and any other forms, each with its forms and the forms that have an outcome; `forms[]` in word order, each with its slice, first tag and the status and reason of every meaning; `produced`, `admitted`, `exhausted` and `unfinished`, whose entries carry their slice, form and tag; `remaining`, every meaning or group not admitted, where an exhausted group's reason begins 'assessment session limit reached' and a meaning with no outcome is 'not attempted' or, when it has an authoring record, 'authored, but no report holds its outcome; rerun its slice with --replay-only'; `outOfScope`; `requests`; and `coverage`, completed as the deck's is. It shows no money or token figures.
- **Requests.** `requests` adds up the Codex and Claude Code requests started by every logged run, per provider, per form (`per_form`) and per slice (`per_slice`). Reused replies are counted apart (`reused`) and not as requests. `runs` counts the logged runs. `unrecorded[]` lists the forms authored before request logging began, whose requests cannot be counted; `complete` is false while it lists any.
- **Records it reads.** It reads only stored records and starts no request:
  - the per-meaning outcome snapshots `STORE/outcomes/<lemma>/<spelling>/sense-<n>.json`, which every `author-form` and `author-slice` run saves for each meaning it reports. A later run of the same meaning and spelling replaces that meaning's snapshot and leaves the others. A meaning without a snapshot, in a store authored before snapshots were saved, takes its outcome from the latest form report that holds it.
  - the authoring records `STORE/authoring/<lemma>/<spelling>/sense-<n>.json`;
  - the request logs `STORE/requests/<lemma>/runs/<run id>.json`. Every `author-form` and `author-slice` run writes one, replay-only runs included, and never rewrites it. A stop that carries requests, such as a provider that cannot be started, writes its requests too. A stop that carries none, such as a failed record write, logs nothing.
  - the baseline `STORE/requests/<lemma>/baseline.json`, written once with the lemma's first log. It lists the spellings authored before request logging began, which the report gives under `requests.unrecorded`, with `complete:false`.

Model review stays provisional. Your listening is the real check.

## Diagnose, repair and review

`submit` reports errors, semantic review flags and per-exercise solver predictions. A well-formed but invalid candidate is saved. Change the proposal and submit again within the budget. Each revision links to its predecessor; resubmitting identical content is idempotent. Structural JSON errors give field paths. `audit REVISION` reruns today's gates without changing the historical record. Mechanical validity cannot authorize learner admission.

```sh
"$app" --home "$store" freeze REVISION
"$app" --home "$store" blind REVISION /tmp/new-blind-packet
```

Give only the new blind directory to a **different reviewer context**. Ask for an answer or explicit uncertainty for every opaque ID. The blind directory includes the actual images. It omits roles, source sentences, rationales and keys. A separate private operator can execute the following commands so that the reviewer has no access to the store before checkpointing.

```sh
"$app" --home "$store" answers REVISION REVIEWER answers.json
"$app" --home "$store" reveal REVISION REVIEWER > disclosed.json
"$app" --home "$store" judge REVISION REVIEWER model judgment.json
```

The answer file is an object mapping each blind ID to a string. The judgment contains an `items` object mapping every ID to `{"verdict":"pass","reason":"..."}` and a `group` object of the same shape. Permitted verdicts are pass, fail and uncertain. Replace model with human for an actual human review. Inspect the full rubric in disclosed.json. Reviewers can disagree. Any fail or uncertain decision on an individual item or the group prevents that revision's admission. Create a new revision for repairs and recruit a fresh reviewer. The CLI enforces ordering and distinct recorded identities; genuine reviewer independence also requires operational separation.

## Render and practice

Use a new output directory. Supply one or more reviewed revision IDs. Local Piper requires a Slovak model and its adjacent JSON configuration. The previously tested adapter runs one inference thread. Piper and ONNX Runtime are installed in the image's system Python, which also supplies Pillow, so the adapter runs with the same `python3`. Fetch the Lili voice first (see [Source data, models and voices](#source-data-models-and-voices)).

```sh
builder/vocab --home "$store" deck my-listening REVISION --pause 4 --piper experiments/slice/piper_cpu.py --voice "$(python3 builder/source_data.py path lili-model)"
xdg-open my-listening/index.html
```

The deck output contains individual MP3s, anonymous images and a static shuffled player. Open it locally or play audio-only files directly. The CLI prints the deck ID for learning records. Keep state.json private; it contains sources, roles, keys, previous proposals and answers. Back up the store alongside the exported deck. Re-rendering produces a new shuffled deck; progress on earlier clips stays available. A known pre-publication failure leaves no playable partial directory. A private deck receipt can recover the clip mapping after interruption at publication.

## Developer verification and design

GNU/Linux, GHC 9.4.8 with bundled packages, system Python 3 with Pillow and Mutagen (audio regression tests), GNU Make and FFmpeg were used. Synthesis also needs Piper 1.9.2, ONNX Runtime and local voice assets; the image provides the first two and [Source data, models and voices](#source-data-models-and-voices) fetches the assets. The [offline feasibility pilot](../docs/feasibility/offline.md) remains the historical record. See also the [treebank source](https://github.com/UniversalDependencies/UD_Slovak-SNK/tree/r2.15). Existing decks require only an MP3-capable browser.

```sh
make -C builder test
export VOCAB_CORE="$PWD/builder/.build/vocab-core"
python3 builder/demo/prepare.py /tmp/fresh-builder-store /tmp/fresh-builder-materials
```

The preparation script uses the real CLI with fresh requests and revisions. By default it reads the morphology database and the UD dev split from the data directory (`python3 builder/source_data.py fetch morphology ud-snk-dev`); VOCAB_MORPH and VOCAB_UD each override one of the two paths. It stops at blind packets. Historical model verdicts are preserved in the example store. They are never silently copied into a fresh evaluation. The vehicle repair script expects the rejected first visual proposal and creates a new frozen revision for another independent evaluation.

Core.hs defines and checks target, exercise, family, control, group and partial solvers. Lifecycle.hs adjudicates typed review evidence; Main.hs exposes the Haskell core. interchange.py validates versioned JSON and transports typed values; source and media adapters isolate external I/O. The vocab shell locks and atomically updates one local manifest. The optional compiled core avoids launching runghc repeatedly. proposal-v1.schema.json is emitted by the same definition used to validate input. Tests exercise the public CLI and pure gates. [Architecture decision](../docs/decisions/ADR-004-experimental-authoring.md) · [Milestone evidence and limitations](../docs/experiments/experimental-vocabulary-builder-results.md)

## Start with a word or phrase before the long sentence

Open the [progressive listening player](demo/listening-paths/index.html) in a local browser. Choose **Getting dressed**, **Relative position** or **Starting operations**. Click **Hear expression**, then **Hear contrast**. Continue to a longer expression when ready. Read the coat panels from left to right as the start and end of one action. The authentic coat group introduces its question in spoken chunks with English meanings before the trials. The **Practice with short sentences** button starts twelve shuffled trials for clothing and five for the other paths. You can go straight to an authentic group or return to a shorter expression.

In preparation, **Show Slovak** reveals the complete expression or contrast currently selected. Click **Hide Slovak** to conceal it. Meaning toggles the English translation of the whole selected expression. **Slow with pauses** asks the voice to phrase the words distinctly during synthesis at its Slow rate. A single word uses the identical Slow file. For new exports, Piper’s alignment support needs ONNX, which the image installs from Debian (1.17.0; 1.18.0 was tested). The shipped deck needs only a browser. The downloadable complete exercise uses normal speed. Adjacent preparation steps may grow by up to three words in length.

Use **Speaking voice** to choose Regulus or Piper Lili for any of the three listening paths. The selected voice supplies the statements, questions, answers and downloadable exercises. An unavailable voice or rate is identified in the player. The [speech comparison](demo/speech-comparison/index.html) lets you hear the same words in two voices and rate clarity, naturalness and volume separately for each voice and delivery. [Listening results and regeneration instructions](../docs/experiments/immediate-speech-quality-results.md)

During assessment, hear the prompt and answer aloud, or type a Slovak answer and press Enter. The player checks typed answers immediately, including known alternatives, and records unrecognized wording as uncertain. Open listening assistance if needed. Commit your response before hearing the model answer, then record correct, incorrect or unsure and optionally the source of difficulty. The assessment never requires typing a transcript of your own answer. The model answer is used for manual self-assessment. After answering, replay the complete exercise with your configured interval or download the fixed-pause MP3. **Inspect progress** shows preparation, assisted and unaided counts, encountered items and counterexamples. Settings allow response interval and advancement threshold changes. Actual listening and written help are logged separately. The local history applies to this bundle and browser profile. Use **Export learning history** to keep a copy before moving the deck or clearing browser data.

The two transfer groups reserve a different published sentence. The factory path has no independently sourced transfer example for the same institutional sense. “First exposure” means first recorded within this player, not proof that you have never heard the source elsewhere.

### Author and rebuild a path

Use [sequences.json](demo/listening-paths/sequences.json) as the version 1 interchange example. Give an agent a permitted published occurrence and its exact form. Ask it to work backwards, record each derivation, explain the sense, and preserve the original wording at the end. Each sequence contains a short and authentic group, optionally a different transfer source. Each group provides strict one-token statement pairs, distinct contexts with reversible keys, and a meaningful target-free control. The existing builder continues to support question-target proposals; this path exporter currently accepts statement-target pairs. An optional step-specific `alternative` needs a `contrastChange` explanation. Have a separate reviewer judge naturalness, source fidelity and actual visuals before learning from new material. The mechanical export is not an independent review.

Keep content-addressed PNGs in a sibling media directory (first 20 hexadecimal characters of SHA-256 plus .png). `prepPictures` supplies the target and foil illustrations. Paired static panels stay visible together. The generated portable directory contains a single HTML entry point, local scripts, independent audio segments and full recordings. Keep the directory together.

```sh
make -C builder test
export VOCAB_CORE="$PWD/builder/.build/vocab-core"
builder/vocab --home "$store" sequence-build builder/demo/listening-paths/sequences.json my-paths --piper-python /usr/bin/python3 --voice "$(python3 builder/source_data.py path lili-model)" --pause 4
xdg-open my-paths/index.html
builder/vocab --home "$store" sequence-history ~/Downloads/listening-history.json
```

The new release suite requires Node.js for the portable policy regressions. The optional real-browser simulations use system Python with Selenium, Chromium and chromedriver, which the image provides: `python3 builder/scaffold/browser_smoke.py`, `interface_smoke.py`, `word_smoke.py` and `audition_smoke.py` in the same directory. `word_smoke.py --only pisat-word` checks the coverage of every form of písať on a fake-published deck, at 1280 and 375 px. Set `VOCAB_CORE` to the compiled core (`builder/.build/vocab-core`, after `make -C builder build`) before running them; otherwise each fake-published deck interprets the Haskell core with `runghc` and takes minutes to build. Run them by hand in the container; they stay outside `make -C builder test`. They use a temporary browser profile and simulated responses. [Evidence and limits](../docs/experiments/progressive-auditory-results.md)

### Release a sequence for assessment

A new or edited group's preparatory audio can be exported immediately. The player opens assessment only for groups with a matching independent-review receipt. The exporter writes the content-derived `reviewId` for each group into the private authoring data in bundle.js. Checkpoint blind responses before exposing the pair keys. After adjudication, place a sibling reviews.json mapping each passing reviewId to a record with verdict, reviewer and evidence locator, then export to a new directory. Treat the receipt as a local reviewer attestation. The application does not authenticate identity. For the shipped demonstration, `PYTHONPATH=builder python3 builder/scaffold/bind_reviews.py` verifies the reviewed stimuli and source against the saved blind packets before generating receipts. A change to the question, key, source, control, sense or referenced assessment picture requires a new receipt. For a plan that `author-form` or `author-slice` published, the receipt also covers every preparation sentence, the text and the contrast of each step, and the player offers no preparation and no assessment until one of its groups is admitted. Previously declined revisions remain in the research record.

In the listening paths, the Speaking voice selector remembers your choice. New listeners start with Regulus when installed. During a listening assessment, **Show prompt text** toggles the current statement and question and records written assistance. **Seen**, **Correct** and **Unaided** count distinct permutations across rounds of this group. **Remaining unseen** counts first encounters still available. **Attempts** counts evaluated responses, including repetitions. Advancement uses the current round’s evidence, so a full Seen bar alone does not advance the learner.

After an answer, the result badge, submitted answer and model answer stay available until you continue. You can play the model answer separately. Under **Playback and progression settings**, turn the short feedback sounds off or adjust their volume. Unassessed answers are silent.

### Learn an encountered word

Open [My Slovak vocabulary](demo/listening-paths/index.html). Enter *otvorili*, select the third-person plural masculine animate reading, then choose **Start learning**. **Word overview** returns to the form inventory and **Continue learning** restores your place. For a missing form such as *otvoríme*, choose **Request learning material**. Import the downloaded JSON with `builder/vocab request-file word-request.json`. The CLI returns the normal authoring packet or records a pending linguistic investigation. Existing submit, review and stop commands still handle proposals, revisions and abstentions.

The file player bundles a research extract for ten headwords. For lookup beyond that sample, run `python3 builder/word_catalog.py "$(python3 builder/source_data.py path morphology)"` and open the localhost address it prints. That mode searches the full local Slovak Morphological Database for both lemmas and encountered spellings. No audio rendering is required. Browser storage is local to the player address; use the same address to resume.

Coverage belongs to a particular sense and form. The factory example has reviewed groups at two levels. Its final group has no unfamiliar-sentence assessment. Selecting a different form may lead to a construction request even after completing both groups. A deck link opens the numbered clip directly; the older decks still use their own progress records.
