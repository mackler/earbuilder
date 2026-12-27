# Word-centred vocabulary and progression

The vocabulary home opens existing personal entries, resolves encountered spellings and saves new requests. The nine-lemma offline inventory uses the 2015-02-05 Slovak Morphological Database from JÚĽŠ SAV / Slovak National Corpus. It retains distinct raw tags for identical spellings. The local server can examine a supplied full database. Without that database, an unmatched spelling is saved for investigation. The inventory records morphological hypotheses, not a dictionary definition, an exhaustive sense inventory, or proof of published occurrence. The study records the publisher's research-use qualification and licensing terms. [Database and usage terms](https://korpus.sk/en/corpora-and-databases/databases/morphology-database/)

| Lemma | Form and selected use | Material |
|---|---|---|
| obliecť | obliecť · perfective infinitive · put clothing on | Published listening staircase and reversible clothing picture practice |
| pod | pod · static location with instrumental | Published listening staircase and dot/board position practice |
| otvoriť | otvorili · past plural · start operating a business | Two reviewed comprehension levels. The factory source token is tagged VLdpcm+. The database lists six additional analyses of the spelling. |
| noha | nôh · genitive plural | Numbered clinical deck group |
| auto | auta · genitive singular | Numbered vehicle/driver deck group |

The overview keeps published wording, source locator, inflectional evidence, contrast and exercise availability separate. Preparation, graded comprehension, level completion and transfer have separate evidence. A grammar-only reading or an available recording cannot earn lexical comprehension credit. No grammar-only sequence or reviewed transfer group is supplied for these three progressive examples. Completing the last reviewed level leaves whole-form and lemma coverage open. Previously encountered spellings, written assistance, distinct responses, requests and sequence bookmarks remain available across sessions at the same player address. Browser-local learning and the CLI's independent authoring/review records serve different purposes.

Each round covers every permutation. Later rounds prioritize trials without a prior unaided success. The existing Haskell evidence gates still require the relevant controls and shortcut counterexamples. Failure on the brothers control can hold a round open but is not attributed to the learner's understanding of *otvoriť*. The control tests working together versus alone in a separate work vignette. Retain its existing review for this milestone. A closer candidate for fresh review is “Otec a strýko pracovali v tej istej továrni. Pracoval každý v inej továrni?” It tests workplace location while omitting the opening verb. It has no approval or recording.

**Try the slice.** Enter *otvorili*, select VLdpcm+, expand an expression, return to the word overview and continue learning. Complete the short-sentence group without assistance to see the recommendation for the published sentence. Enter *otvoríme* to request missing material. Enter *rukami* to inspect the instrumental plural of *ruka*. Importing a request twice reopens its original packet. A request lacking linguistic information is recorded as pending. Proposals and abstentions remain in the existing authoring store; the browser does not claim autonomous generation or automatic synchronization.

**Reproduce.** Run `make -C builder test` followed by `python3 builder/scaffold/word_smoke.py`, `python3 builder/scaffold/browser_smoke.py` and `python3 builder/scaffold/interface_smoke.py`. Rebuild the morphology sample with `python3 builder/word_catalog.py DATABASE.xz --build-sample`. The existing speech assets are reused.

The full database lookup also resolved *ženami* to *žena*, SSfp7, through the local HTTP endpoint. Browser tests use simulated learner responses; they do not establish learner mastery.

## Changed files

- `builder/README.md`
- `builder/demo/clinical-deck/index.html`
- `builder/demo/listening-paths/bundle.js`
- `builder/demo/listening-paths/index.html`
- `builder/demo/listening-paths/player.js`
- `builder/demo/listening-paths/sequences.json`
- `builder/demo/mixed-deck/index.html`
- `builder/media.py`
- `builder/scaffold/browser_smoke.py`
- `builder/scaffold/examples.py`
- `builder/scaffold/index.html`
- `builder/scaffold/interface_smoke.py`
- `builder/scaffold/package.py`
- `builder/scaffold/player.js`
- `builder/scaffold/word-inventory.json`
- `builder/scaffold/word_smoke.py`
- `builder/tests/words.py`
- `builder/vocab`
- `builder/word_catalog.py`
- `docs/experiments/word-centred-progression-results.md`
