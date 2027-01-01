# Coverage of every form of písať on its word overview: results

Issue #13, the last slice of #5. This is the implementer's report. It covers the word overview's coverage of every form of *písať*, the player's rule that authored material plays nothing before review, and one report of the whole word with its request counts. It builds on #10 (the infinitive), #11 (the present tense) and #12 (the past tense, imperative and transgressive).

## Outcome: the overview, the review rule and the report are in place; the real material is not yet produced

- **The word overview.** The word page of písať has a collapsed section, 'Coverage of every form'. It lists every analysis of the word per meaning, in word order: the infinitive, the present tense, then the past tense, the imperative and the transgressive, then any other form. A nested list gives the out-of-scope forms: negated forms, and forms filed under a separate headword such as the participles, each with its reason. Each line carries one of five statuses: Admitted · ready to practise, Waiting for review, Not admitted by review, Not covered and Out of scope. Every status except the first gives its reason. A group whose three assessment sessions are used up shows as Waiting for review, with the reason 'assessment session limit reached'.
- **Nothing playable before review (Q1).** A plan that `author-form` or `author-slice` published offers no preparation and no assessment until one of its groups has passed two Claude Code assessments. Its section of the word page says 'Waiting for review · nothing can be played until two independent assessments pass.'. Continue learning is not offered for it: startup remains at the vocabulary home, with no Continue learning button for this material.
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
- **Existing rows keep their place.** A fresh row replaces the deck's row of its analysis where that row stands. Each missing analysis is added after the last row of its meaning, in form and analysis order; a meaning without rows takes its place after the nearest preceding meaning that has some. A repeated identical publication therefore writes the same `coverage.json`. `form_coverage.completed_rows` is the one rule for the deck and for the word report, which first puts its rows in meaning order, as the deck's merge leaves them.
- **A command, not the player.** The whole-word report is a command. The requirements allowed either, and the player cannot read the store's records.
- **Outcome snapshots.** Every `author-form` and `author-slice` run saves one snapshot per meaning it reports, `STORE/outcomes/<lemma>/<NFC spelling>/sense-<n>.json`. The reason: a form's report is rewritten by each run of that form, so a later `--sense` run, or a run under another analysis of the same spelling, hid the earlier meanings. A meaning without a snapshot, in a store authored before snapshots, falls back to the latest form report of its form that holds it. Every value read is checked against its closed shape first (`word_report.report_identity`, `parse_legacy_report`, `parse_snapshot`); an unusable one is a JSON problem naming the file.
- **Request logs and the baseline.** Every `author-form` and `author-slice` run writes its own request log, `STORE/requests/<lemma>/runs/<run id>.json`, never rewritten, replay-only runs included. A stop that carries requests logs them. The lemma's first log also writes `baseline.json` once, listing the spellings already authored before logging began. The report lists those under `requests.unrecorded`, with `complete:false`, since their requests cannot be counted. Limitation: a stop that carries no requests, such as a failed record write, logs nothing.
- **No retry mechanism.** A group whose three assessment sessions are used up stays Waiting for review until Codex drafts its exercises again (the requirements' default).

## Checks run

Each step's tests were written and seen to fail before its code, and passed after it. The times are from this run.

- S11, the assessors judge each step's text and contrast: `tests/receipt_identity.py` and `tests/assessments.py` passed; `tests/player-browser.cjs` passed on the rebuilt shipped deck.
- S1, the status labels: `tests/policy-browser.cjs` and `tests/player-browser.cjs` passed. `word_smoke.py --only pisat-infinitive` failed first on the old label, in 9 minutes, because it builds its own fake-published deck. After the code it passed in 24 s against a deck built once with `tests/fixtures/publish_deck.py` (`--deck`).
- S2, nothing playable before review: `policy-browser.cjs`, `player-browser.cjs` (with the new `waitingMaterial` scenario), `publishedMaterial` against the fixture deck, and `word_smoke.py --only pisat-infinitive --deck` passed. The fixture deck was refreshed with `sequence-refresh`, the project's build command, instead of being rebuilt, since the change was to the player alone.
- S3, completed coverage on publication: the discovery of every test module, `tests/word_reporting.py`, `tests/coverage_report.py`, `tests/publishing.py CompletedCoverage MergedCoverage`, and `tests/slice_authoring.py SlicePublish FirstFormPublication SharedCoverageRefresh` passed. `publishedCoverage,sharedCoverage` passed against a deck published with `publish_deck.py --slice present`, which took 14 minutes to build. `tests/authoring.py Publish` found two tests that assumed the deck holds only the report's rows, and the idempotence test found that a second identical publication reordered `coverage.json`; after both corrections the four affected tests passed.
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

## Corrections after the work review

The work review found six points to correct, and the plan added steps S12–S18 for them. Each step was committed on its own. The times are from this run, on 1 Jan 2027, with `VOCAB_CORE` set to the compiled core.

- S12, `word-report` reads its lemma in NFC. `OwnStore.test_nfd_lemma` first failed because the NFD spelling's report had no forms. After the fix, `tests/word_report_cli.py OwnStore` passed (3 tests, 26 s).
- S13, a morphology file that is not an xz stream. The three new `test_malformed_morphology` tests, for `word-report`, `author-form` and `author-slice`, first failed on a Python traceback. After `lzma.LZMAError` was added to the errors caught, they passed, together with `test_unknown_form_reported_before_treebank` and the two `WordReportCommand` users of the moved helper (96 s in all).
- S14, `word_units` in one linear pass. The quadratic code took 30.13 s on 7 + 12,000 units, so the bound is 3.0 s. `WordUnits.test_many_units` first failed at 28.87 s. After the change, the whole of `tests/word_reporting.py` passed in 5.6 s.
- S15, existing rows keep their place. The old merge took 30.31 s on the 5,000/5,000-meaning input of `MergedCoverage.test_many_meanings`, so the bound is 3.03 s. It first failed at 30.25 s. `test_fresh_row_replaced_in_place`, `test_existing_rows_keep_their_order`, `test_rows_outside_the_units_kept_in_place` and the rewritten `CompletedCoverage.test_property` first failed on their assertions.
  - The guards were written before the code and passed against the old code: the five `PublishedCoverage` tests, the two `WordReport` tests, and `test_republication_identical` in `SlicePublish` and `SharedCoverageRefresh`, with `Publish.test_publication_and_idempotence`.
  - After the change to `completed_rows` alone, every `PublishedCoverage` guard and both `WordReport` tests failed. After the in-place merge, the `PublishedCoverage` guards passed. After the sort in `word_report.report`, the two `WordReport` tests passed.
  - The step's check then passed: `tests/publishing.py MergedCoverage CompletedCoverage PublishedCoverage` (20 tests, 5 s) and `tests/word_reporting.py WordReport` (11 tests, 6 s).
  - The integration runs did not fit in the check's 2 minutes, so they did not run after the change. Before the change they took 275 s (`SlicePublish`), 134 s (`SharedCoverageRefresh`) and 168 s (`Publish.test_publication_and_idempotence`). `make -C builder test` includes them.
- S16, one player helper writes each coverage entry's label and reason. The change affects no behaviour. `policy-browser.cjs` and `player-browser.cjs` with `wordCoverageShown,presentCoverage` passed before and after, unchanged, on the shipped deck rebuilt with `sequence-refresh`.
- S17, test-only: four request-log refusals and the snapshot row multiset. `RequestLogFormat` (7 tests) and `MeaningSnapshots` (2 tests) passed; no program change was needed.
- S18, test-only: the remaining refusals of `parse_snapshot` and `parse_legacy_report`. `tests/word_reporting.py WordReport` (11 tests) passed; no parser change was needed.
- Final end-to-end run after the corrections, on 1 Jan 2027. The shipped deck was first rebuilt with `sequence-refresh`, which left it unchanged. The scripts ran one at a time, with `timeout 1200` and `VOCAB_CORE` set:
  - `python3 builder/scaffold/browser_smoke.py`: exit 0 in 111 s;
  - `python3 builder/scaffold/interface_smoke.py`: exit 0 in 122 s, at 390×844 and 1280×900;
  - `python3 builder/scaffold/audition_smoke.py`: exit 0 in 27 s;
  - `python3 builder/scaffold/word_smoke.py`: the first run ended after 24 s with exit 1. In its first scenario, `otvorit`, the browser's download of the 'Request learning material' file did not appear within the scenario's 5-second wait. No change of this run touches that path. `--only otvorit` then passed twice, in 54 s each. A second run of the whole script, every scenario including `pisat-word`, ended with exit 0 in 13 min 4 s.

## Corrections after the second work review

The second work review found two points to correct, and the plan added steps S22 and S23 for them. Each was committed on its own. The times are from this run, on 1 Jan 2027, with `VOCAB_CORE` set to the compiled core.

- S22, test-only: each per-field refusal case of `parse_legacy_report` now asserts the field's name as well as its entry (`meanings[0]` with `number`, `gloss`, `status` or `reason`; `senses[0]` with `id` or `number`; `rows[0]` with `sense`). `tests/word_reporting.py WordReport.test_parse_legacy_report` passed; no case required a parser change.
- S23, deck finalization brings coverage rows in line with the receipts that still admit their groups. `scaffold.package.finish`, used by `sequence-refresh` and every publication, now reconciles `coverage.json` with the groups' `reviewed` flags before bundling it, and rewrites the file only when it changes.
  - Settled rule: a row of an authored plan is admitted only when the plan has groups and every group is reviewed. An admitted row whose plan is only partly admitted becomes waiting for review, not admitted, with the reason 'the review receipt no longer matches the material; two new assessments are needed' and the reviewed levels. This is how `form_coverage.outcome_of` writes such a row at authoring time, so a refresh of an unchanged, partly admitted plan keeps its authoring row. The player still lets the owner practise the admitted level. Other rows keep their status and reason; rows of hand-made plans and rows without a plan are untouched.
  - The pure tests `tests/publishing.py ReconciledCoverage` (6 tests) first failed on their assertions against a stub that returned the coverage unchanged. The four `tests/receipt_identity.py CoverageFollowsReceipts` tests, through `sequence-refresh` and `publish.publish`, first failed at the simulated-browser scenario `receiptCoverage`, which found 'Admitted · ready to practise' for a plan no receipt admitted.
  - One fixture of `test_rows_kept` was corrected before the code passed: its row of another lemma named a plan in the deck. Real plan names carry their lemma, so it now names its own plan.
  - The step's checks passed after the change: `tests/publishing.py ReconciledCoverage Commit DeckWriterLocks PublishedCoverage` (15 tests, 11 s); `tests/receipt_identity.py` (13 tests, 61 s); `node tests/player-browser.cjs` on the shipped deck (exit 0, 8 s), which does not run `receiptCoverage`; `tests/authoring.py Publish.test_publication_and_idempotence` (103 s); and `tests/slice_authoring.py SlicePublish.test_republication_identical` (167 s). The last two together took longer than the step's 2-minute budget.
- S25, final end-to-end run after the second corrections, on 1 Jan 2027. The shipped deck was first rebuilt with `sequence-refresh`, which left it unchanged. The shipped deck has no `coverage.json`, so S23's change writes none there. The scripts ran one at a time, with `timeout 1200` and `VOCAB_CORE` set:
  - `python3 builder/scaffold/word_smoke.py`: exit 0 in 415 s, every scenario including `pisat-word`; `pisat-shipped` skipped itself because the shipped deck has no published písať material;
  - `python3 builder/scaffold/browser_smoke.py`: exit 0 in 52 s;
  - `python3 builder/scaffold/interface_smoke.py`: exit 0 in 52 s, at 390×844 and 1280×900;
  - `python3 builder/scaffold/audition_smoke.py`: exit 0 in 15 s.

## Unresolved points for the owner

- Whether the decision that nothing plays before review (Q1) should be recorded as an ADR. Decisions are documented outside Interloq.
- The real material, and so the real overview and request counts, still depend on the real runs of #10, #11 and #12.
