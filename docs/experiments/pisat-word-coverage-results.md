# Coverage of every form of písať on its word overview: results

Issue #13, the last slice of #5. This is the implementer's report. It covers the word overview's coverage of every form of *písať*, the player's rule that authored material plays nothing before review, and one report of the whole word with its request counts. It builds on #10 (the infinitive), #11 (the present tense) and #12 (the past tense, imperative and transgressive).

## Outcome: the overview, the review rule and the report are in place; the real material is not yet produced

- **The word overview.** The word page of písať has a collapsed section, 'Coverage of every form'. It lists every analysis of the word per meaning, in word order: the infinitive, the present tense, then the past tense, the imperative and the transgressive, then any other form. A nested list gives the out-of-scope forms: negated forms, and forms filed under a separate headword such as the participles, each with its reason. Each line carries one of five statuses: Admitted · ready to practise, Waiting for review, Not admitted by review, Not covered and Out of scope. Every status except the first gives its reason. A group whose three assessment sessions are used up shows as Waiting for review, with the reason 'assessment session limit reached'.
- **Nothing playable before review (Q1).** A plan that `author-form` or `author-slice` published offers no preparation and no assessment until one of its groups has passed two Claude Code assessments. Its section of the word page says 'Waiting for review · nothing can be played until two independent assessments pass.'. Continue learning is not offered for it, and a saved state of it opens the word overview with the same notice.
- **Completed coverage.** Every `--publish` stores the paradigm's forms in word order (`units`) and its out-of-scope forms in the deck's `coverage.json`. It completes a row for every analysis and meaning: the outcome of another analysis of the same spelling and meaning where there is one, else 'not attempted'. Rerunning a slice's `--replay-only --publish` command completes a deck published earlier.
- **One report of the whole word.** `builder/vocab word-report písať` reads the records the three slices leave behind and starts no request. It prints and saves `STORE/reports/písať.json`: what was produced, what review admitted, what remains, the out-of-scope forms, and the requests of all logged runs per provider, form and slice. Reused replies are listed apart and not counted as requests.

**The real material is still not produced.** The store `data/authoring-store` does not exist: #10, #11 and #12 reported that Codex was not installed in the running container, so none of their real runs took place. The shipped deck holds no písať plan and no `coverage.json`, so its word overview shows no coverage section for písať yet.

For the real word, the report was run once, on an empty store, on 1 Jan 2027; it starts no request:

```sh
builder/vocab --home scratch/s7-word-store word-report písať > scratch/s7-word-report.json 2> scratch/s7-word-report.err
```

It exited 0 and saved `scratch/s7-word-store/reports/písať.json`. This command prints its counts: forms, meanings of all forms, out-of-scope forms, admitted groups, remaining entries and requests.

```sh
python3 -c "import json,sys;r=json.load(open(sys.argv[1]));print(len(r['forms']),sum(len(f['meanings']) for f in r['forms']),len(r['outOfScope']),len(r['admitted']),len(r['remaining']),r['requests']['total'])" STORE/reports/písať.json
```

Here STORE is the store used. For the empty store it printed `15 75 156 0 75 0`: the real paradigm's 15 forms, each with the five meanings of `data/senses/pisat.json`, all 'not attempted'; 156 out-of-scope forms; nothing admitted; no requests. Once the slices' real runs exist, rerun the report with `--home data/authoring-store`.

Model review stays provisional. Your listening is the real check.

## Choices made in implementing

- **Which plans are authored material.** The player treats a plan as authored when its `source.basis` is an object. `author-form` and `author-slice` record the ADR-008 basis on every plan they publish; the hand-made demo paths have none and keep their earlier rule, under which preparation plays before review. This keeps the rule free of a hard-coded word. It is an assumption.
- **Preparation once one group is admitted.** An authored plan is playable once at least one of its groups has passed two assessments. The reason: every assessor now also judges every preparation sentence, each step's text and its contrast. `assessment.judgment_prompt` sends both, the judgment prompt (`prompts/judge-v1.md`) asks the assessor to judge each, and `scaffold.package.assessment_id` covers both, so a changed contrast invalidates the receipt. Before, only the texts were judged and covered. No real assessment existed, so no produced material lost its receipt. Replies cached for the old prompt no longer match, since the reply cache is keyed by prompt; that is intended. In a partly admitted plan, an unreviewed group keeps the notice 'Independent group review is pending. Preparation is available.'.
- **Labels only.** The five statuses are labels in the player. The machine statuses of coverage rows and reports (`admitted`, `awaiting-review`, `exhausted`, `not-admitted`, `uncovered`) are unchanged, so reports keep telling an exhausted group apart.
- **The infinitive in word order.** `word_report.word_units` places the infinitive (an affirmative `VI…+` tag) first, then each `author-slice` slice, then every other form. The infinitive was not made an `author-slice` slice, since that was not asked for.
- **One order of the deck's rows.** The completion writes the rows in one order, meaning, then form, then analysis, whatever order the merge left them in, and then any row outside the listed analyses. Without it, a second identical publication reordered `coverage.json`, and the deck was no longer byte-identical. The plan had kept every existing row in place; this is the one change from it. `form_coverage.completed_rows` is the one rule of the deck and of the word report.
- **A command, not the player.** The whole-word report is a command. The requirements allowed either, and the player cannot read the store's records.
- **Outcome snapshots.** Every `author-form` and `author-slice` run saves one snapshot per meaning it reports, `STORE/outcomes/<lemma>/<NFC spelling>/sense-<n>.json`. The reason: a form's report is rewritten by each run of that form, so a later `--sense` run, or a run under another analysis of the same spelling, hid the earlier meanings. A meaning without a snapshot, in a store authored before snapshots, falls back to the latest form report of its form that holds it. Every value read is checked against its closed shape first (`word_report.report_identity`, `parse_legacy_report`, `parse_snapshot`); an unusable one is a JSON problem naming the file.
- **Request logs and the baseline.** Every `author-form` and `author-slice` run writes its own request log, `STORE/requests/<lemma>/runs/<run id>.json`, never rewritten, replay-only runs included. A stop that carries requests logs them. The lemma's first log also writes `baseline.json` once, listing the spellings already authored before logging began. The report lists those under `requests.unrecorded`, with `complete:false`, since their requests cannot be counted. Limitation: a stop that carries no requests, such as a failed record write, logs nothing.
- **No retry mechanism.** A group whose three assessment sessions are used up stays Waiting for review until Codex drafts its exercises again (the requirements' default).

## Checks run

Each step's tests were written and seen to fail before its code, and passed after it. The times are from this run.

- S11, the assessors judge each step's text and contrast: `tests/receipt_identity.py` and `tests/assessments.py` passed; `tests/player-browser.cjs` passed on the rebuilt shipped deck.
- S1, the status labels: `tests/policy-browser.cjs` and `tests/player-browser.cjs` passed. `word_smoke.py --only pisat-infinitive` failed first on the old label, in 9 minutes, because it builds its own fake-published deck. After the code it passed in 24 s against a deck built once with `tests/fixtures/publish_deck.py` (`--deck`).
- S2, nothing playable before review: `policy-browser.cjs`, `player-browser.cjs` (with the new `waitingMaterial` scenario), `publishedMaterial` against the fixture deck, and `word_smoke.py --only pisat-infinitive --deck` passed. The fixture deck was refreshed with `sequence-refresh`, the project's build command, instead of being rebuilt, since the change was to the player alone.
- S3, completed coverage on publication: the discovery of every test module, `tests/word_reporting.py`, `tests/coverage_report.py`, `tests/publishing.py CompletedCoverage MergedCoverage`, and `tests/slice_authoring.py SlicePublish FirstFormPublication SharedCoverageRefresh` passed. `publishedCoverage,sharedCoverage` passed against a deck published with `publish_deck.py --slice present`, which took 14 minutes to build. `tests/authoring.py Publish` found two tests that assumed the deck holds only the report's rows, and the idempotence test found the reordering described above; after both corrections the four affected tests passed.
- S4, the coverage of every form: `policy-browser.cjs`, `PLAYER_BROWSER_ONLY=wordCoverageShown,presentCoverage` and `word_smoke.py --only pisat-word --deck` passed. The smoke scenario took 3 min 21 s, over the step's 2-minute bound, because its worst case refreshes a copy of the deck; it ran to completion.
- S5, the request logs: `tests/request_logging.py`, the four `SliceAuthoring` logging tests, `test_cli_six_forms` and `tests/form_authoring.py FormAuthoring` passed.
- S9, the outcome snapshots: `MeaningSnapshots`, `test_snapshots_saved`, `test_slice_report_fields` and `test_form_as_given_in_report` passed.
- S6, `word-report`: `tests/word_reporting.py`, `tests/word_report_cli.py`, `SlicePublish` and `SharedCoverageRefresh` passed.

- Final end-to-end run, on 1 Jan 2027, after rebuilding the shipped deck with `sequence-refresh`, one script at a time with `timeout 1200`:
  - `python3 builder/scaffold/word_smoke.py`, every scenario including `pisat-word`: exit 0 in 8 min 50 s;
  - `python3 builder/scaffold/browser_smoke.py`: exit 0 in 65 s;
  - `python3 builder/scaffold/interface_smoke.py`: exit 0 in 67 s, at 390×844 and 1280×900;
  - `python3 builder/scaffold/audition_smoke.py`: exit 0 in 18 s.

  A first run of `word_smoke.py` without `VOCAB_CORE` was cut off at 20 minutes. Without it, every call of the Haskell core is interpreted with `runghc`, so each fake-published deck took about 9 minutes to build; this also explains the long builds in the step checks above. With `VOCAB_CORE` naming the compiled core (`builder/.build/vocab-core`, after `make -C builder build`), as `make -C builder test` sets it for the Python tests, the whole script took 8 min 50 s. Run the real-browser simulations with it set.

Browser checks use simulated responses, never the owner's listening.

## Unresolved points for the owner

- Whether the decision that nothing plays before review (Q1) should be recorded as an ADR. Decisions are documented outside Interloq.
- The real material, and so the real overview and request counts, still depend on the real runs of #10, #11 and #12.
