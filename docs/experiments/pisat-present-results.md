# Learning material for písať's present tense: results

Issue #11, the second slice of #5. This is the implementer's report. It covers the six affirmative present-indicative forms of *písať* (píšem, píšeš, píše, píšeme, píšete, píšu) across the meanings of `data/senses/pisat.json`, using the pipeline of #10.

## Outcome: the command is in place, the real material is not yet produced

`builder/vocab author-slice písať present` now drives the whole slice with one command. It:
- selects the present forms from the morphology database;
- authors each form exactly as `author-form` does, with one shared deadline and one request ledger;
- writes each form's report and a combined report;
- with `--publish`, publishes all six forms in one staged commit.

The word overview shows each present form's coverage per meaning when that form is selected in the form picker. All of this ran end to end against the fake agents and fake synthesisers. The player's browser harness accepted a present-only deck published by `author-slice`.

**Blocker: no real material was produced.** On 1 Jan 2027 `python3 builder/scaffold/check_toolchain.py` printed `executable not found: codex`. Commit 9732f39 installs Codex 0.155.1 in `container/Dockerfile` (ADR-012), but the running container predates a rebuild. The only Codex executables in the container are Interloq's own reviewer copy (`/opt/interloq/…`) and a Codex app-server daemon under `~/.codex/packages`. Neither was used as a substitute, because ADR-011 names Codex and Claude Code as the providers and the plan forbids a substitute. The fakes were never used for real material.

The blocker ended the step at its first check, so none of the following exists yet:
- the startup time O and the request timeouts;
- any authoring round;
- the statuses and bases (verbatim or modified, ADR-008) of the forms and meanings;
- admitted, exhausted and remaining groups;
- request counts.

The shipped deck still holds no písať plan and no `coverage.json`. `data/senses/pisat.json` is present and holds five meanings.

**To produce the material**, rebuild the image (see builder/README.md, *Rebuilding the image*) and check that `check_toolchain.py` prints `toolchain ok`. Then, from the checkout root:
1. Fetch the sources: `python3 builder/source_data.py fetch morphology ud-snk-train ud-snk-dev ud-snk-test lili-model lili-config` and `python3 builder/scaffold/fetch_regulus.py`.
2. Measure the startup time O on the empty store `data/authoring-store`: `mkdir -p scratch && s=$(date +%s); timeout 1170 builder/vocab --home data/authoring-store author-slice písať present --replay-only --deadline-seconds 1140 > scratch/s6-measure.json 2> scratch/s6-measure.err; rc=$?; echo "exit $rc, O=$(( $(date +%s) - s )) s"`. Use O only if the exit status is 0 and `scratch/s6-measure.json` parses as a report. Otherwise stop, and read the problem in `scratch/s6-measure.err`, or the exit status 124, which means the timeout cut the command off. #10 measured 47.9 s for one form.
3. Let R = floor(1140 − 2·O). If R < 1 (O ≥ 570 s), do not start any round: no request could finish, and `author_form.budgets` would read `--request-timeout 0` as its 1200 s default, past the 1170 s shell timeout. Round n is `timeout 1170 builder/vocab --home data/authoring-store author-slice písať present --deadline-seconds 1140 --request-timeout T > scratch/s6-round-<n>.json 2> scratch/s6-round-<n>.err`, with T = R in the first round. In each later round, T = min(R, ceil(1.5·L)), and at least 1, where L is the longest non-null `requestSeconds` (Codex or Claude Code) over the rounds so far. T goes back to R after a request is cut off by its timeout. Repeat while the report shows `deferred: true` or a non-empty `unfinished`, up to 15 rounds. Any non-zero exit (a stop, or 124 from the timeout) ends the rounds: keep that round's `.err` file and the last successful round's `.json`. `STORE/reports/písať-present.json` is also rewritten only by a run that succeeds.
4. Publish: `timeout 1170 builder/vocab --home data/authoring-store author-slice písať present --replay-only --deadline-seconds 1140 --publish builder/demo/listening-paths > scratch/s6-publish.json 2> scratch/s6-publish.err`, repeated while `renderDeferred` is true, up to 5 times. A non-zero exit stops the repetition; the problem is in `scratch/s6-publish.err`.

Exhausted groups stay exhausted. Redrafting a frozen record is your deliberate step.

## Choices made in implementing

- **The slice's forms.** `builder/slices.py` holds the closed slice set, only `present` for now. A present tag is an SNK verb tag of exactly six characters: `VK`, aspect, number `s` or `p`, person `a`, `b` or `c`, and `+`. Malformed tags are skipped. A syncretic spelling contributes only its present tag. Several spellings of one person and number would each be authored, ordered by spelling.
- **Errors.** An unknown slice stops with `unknown slice X; known: present`. A paradigm without present forms stops with `the morphology has no present-tense forms of LEMMA`. Both stops come before any treebank is read. A missing or invalid senses file stops as for `author-form`.
- **One deadline, grouped calls.** The forms share one agent budget built from the clock's first reading. Each form's requests stay grouped until a stop or the report, so a later form's provider failure still reports every earlier request in `requests.per_form`.
- **Reports.** Each form's report is the one `author-form` writes. The combined report is `STORE/reports/písať-present.json`, described in builder/README.md.
- **Publication.** The command publishes once, after all forms are authored, with every form's plans, admitted receipts and coverage rows. The unused `form` and `tag` parameters of `scaffold/publish.py` were removed. `author-form` and `author-slice` now share one publication function.
- **The reports' field `form`.** `author-form`'s report carries the form as given on the command line, in its `form` field and its file name alike, also when it is typed in decomposed Unicode. `author-slice` has no form argument, so its per-form reports carry the database's spelling.

## Changed files

- `builder/slices.py`, `builder/author_slice.py` (new).
- `builder/author_form.py`: per-form interface (`lexical_inputs`, `sentence_inputs`, `author_unit`, `form_report`, `save_report`, `plans_and_receipts`).
- `builder/author_report.py`: `slice_report`.
- `builder/vocab`: the `author-slice` subcommand.
- `builder/scaffold/publish.py`: unused parameters removed.
- Tests: `builder/tests/slice_selection.py`, `form_authoring.py` and `slice_authoring.py` (new); `fixtures/slice_scenario.py` (new); `fixtures/authoring_scenario.py` and `fixtures/publish_deck.py` (`--slice present`); `publishing.py` (calls without the removed parameters); `player-browser.cjs` (per-form coverage scenario, and `publishedMaterial()` selecting each plan's form).
- `builder/README.md`: *Author a slice with `author-slice`*.

## Checks run

Every check ran with fakes, and none establishes linguistic quality. All passed:
- `slice_selection` (9 tests, including a 20,000-unit paradigm; its shuffled-paradigm test shuffles all 11 fixture units);
- `form_authoring` (4 tests, including the regression for a form typed in decomposed Unicode);
- all 13 tests of `slice_authoring`: `SliceAuthoring` (9 tests), `SlicePublish` (3 tests) and `SliceDeferredRender` (1 test);
- `publishing.Lock` and `publishing.Commit`;
- `authoring.ReportedStatus`, `GroupFailures` and `ReportProperty`;
- a selection of `authoring.AuthorForm` (7 tests) and `authoring.Publish.test_failure_atomicity`;
- `player-browser.cjs` against the shipped deck, against a present-only deck from `publish_deck.py --slice present`, and against an infinitive deck from its default mode.
- after the work review's corrections: `form_authoring` (4 tests), `slice_authoring.SliceAuthoring.test_cli_six_forms`, `test_later_form_provider_failure` and `test_zero_deadline`; `authoring.AuthorForm` did not fit the two-minute check budget and is left to the full suite. `slice_selection` (9 tests) passed again.

The whole of `authoring.AuthorForm` and `authoring.Publish` is left to the full suite, `make -C builder test`. `SlicePublish` takes about two minutes, because publishing six plans renders their Lili and Regulus audio through the production encoders.

## Limitations

- Model review is provisional, and your listening is the real check, once real material exists.
- The browser tests used simulated responses.
- Past, imperative and transgressive forms, coverage across forms and the final whole-word report are later slices.
