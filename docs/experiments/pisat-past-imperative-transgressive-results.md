# Learning material for písať's past-tense, imperative and transgressive forms: results

Issue #12, the third slice of #5. This is the implementer's report. It covers the affirmative past-tense (l-participle), imperative and transgressive forms of *písať* (písal, písala, písalo, písali, píš, píšme, píšte, píšuc) across the meanings of `data/senses/pisat.json`, using the pipeline of #10 and the `author-slice` command of #11.

## Outcome: the command is in place, the real material is not yet produced

`builder/vocab author-slice písať past-imperative-transgressive` now drives the whole slice with one command. It:
- selects the slice's forms from the morphology database, one per spelling. Against the real database it selects exactly písal `VLesai+`, písala `VLesaf+`, písalo `VLesan+`, písali `VLepah+`, píš `VMesb+`, píšme `VMepa+`, píšte `VMepb+` and píšuc `VHe+`;
- authors each form exactly as `author-form` does, with one shared deadline and one request ledger;
- writes each form's report and the combined report `STORE/reports/písať-past-imperative-transgressive.json`, with the agent requests used;
- keeps a coverage row for every analysis of each form (písal has six, písali seven);
- with `--publish`, publishes every form in one staged commit.

In the word overview, selecting any analysis of a shared spelling (for example písal under `VLescm+`) shows that analysis's coverage per meaning. It also shows the spelling's plan and its Start learning button. All of this ran end to end against the fake agents and fake synthesisers. The player's browser harness accepted a deck published by `author-slice … past-imperative-transgressive` from fixtures.

**Blocker: no real material was produced.** On 1 Jan 2027 `python3 builder/scaffold/check_toolchain.py` printed `executable not found: codex` (`scratch/s5-toolchain.txt`). This is the same blocker that #11 reported. Commit 9732f39 installs Codex 0.155.1 in `container/Dockerfile` (ADR-012), but the running container predates a rebuild. ADR-011 names Codex and Claude Code as the providers, so no substitute was used: not Interloq's own reviewer copy under `/opt/interloq`, not the Codex app-server under `~/.codex/packages`, and never the fakes. The step ended at its first check. No request was sent, and the sources were not fetched.

So none of the following exists yet:
- the startup time O and the request timeouts;
- any authoring round;
- the statuses and bases (verbatim or modified, ADR-008) of the forms and meanings;
- admitted, exhausted, remaining and unfinished groups;
- request counts;
- a publication.

The store `data/authoring-store` does not exist yet. The shipped deck still holds no písať plan and no `coverage.json`. `data/senses/pisat.json` is present and holds five meanings.

**To produce the material**, rebuild the image (see builder/README.md, *Rebuilding the image*) and check that `python3 builder/scaffold/check_toolchain.py` prints `toolchain ok`. Then, from the checkout root, one command at a time:
1. Fetch the sources: `python3 builder/source_data.py fetch morphology ud-snk-train ud-snk-dev ud-snk-test lili-model lili-config`, then `python3 builder/scaffold/fetch_regulus.py`. If either command exits non-zero, stop and report the blocker: do not measure O, author or publish.
2. Measure the startup time O: `mkdir -p scratch && s=$(date +%s); timeout 1170 builder/vocab --home data/authoring-store author-slice písať past-imperative-transgressive --replay-only --deadline-seconds 1140 > scratch/s5-measure.json 2> scratch/s5-measure.err; rc=$?; echo "exit $rc, O=$(( $(date +%s) - s )) s"`.
   - Use O only if the exit status is 0 and `scratch/s5-measure.json` parses as a report.
   - Exit 1 is a stop, with the problem in `scratch/s5-measure.err`. A missing or invalid senses file is such a stop.
   - Exit 124 means the timeout cut the command off.
3. Let R = floor(1140 − 2·O). If R < 1, start no round.
   - Round n is `timeout 1170 builder/vocab --home data/authoring-store author-slice písať past-imperative-transgressive --deadline-seconds 1140 --request-timeout T > scratch/s5-round-<n>.json 2> scratch/s5-round-<n>.err`.
   - In round 1, T = R. In each later round, T = min(R, ceil(1.5·L)), and at least 1, where L is the longest non-null `requestSeconds` value (Codex or Claude Code) over the rounds so far. After a round in which a request was cut off by its timeout, T goes back to R.
   - Repeat while the report shows `deferred: true` or a non-empty `unfinished`, up to 15 rounds.
   - Any non-zero exit ends the rounds. Keep that round's `.err` file and the last successful round's `.json`.
4. Publish: `timeout 1170 builder/vocab --home data/authoring-store author-slice písať past-imperative-transgressive --replay-only --deadline-seconds 1140 --publish builder/demo/listening-paths > scratch/s5-publish-<k>.json 2> scratch/s5-publish-<k>.err`.
   - Repeat while `renderDeferred` is true, up to 5 times. A non-zero exit stops the repetition.
   - Publish even if nothing was admitted. The deck then shows each meaning's status and reason per form.

Exhausted groups and frozen records stay as they are. Redrafting them is your deliberate step (builder/README.md, *Frozen records*).

Model review stays provisional, once real material exists. Your listening is the real check.

## Choices made in implementing

- **One slice name.** The past-tense, imperative and transgressive forms form one slice, `past-imperative-transgressive`, because one command drives the whole issue. `builder/slices.py` keeps the slices a closed set, `present` and `past-imperative-transgressive`. An unknown slice stops with `unknown slice X; known: present, past-imperative-transgressive`. A paradigm without any of the slice's forms stops with `the morphology has no past-tense, imperative or transgressive forms of LEMMA`.
- **Closed tag shapes.** A slice is a table of parts, each a closed set of affirmative SNK tag shapes with a sort key. Everything else is skipped, negated (`-`) tags included:
  - past: `VL`, aspect `d`/`e`/`j`, number `s`/`p`, person `a`/`b`/`c`, gender `m`/`i`/`f`/`n`/`h`/`o`, then `+`;
  - imperative: `VM`, aspect, number, person, `+`;
  - transgressive: `VH`, aspect, `+`.
  - The present slice goes through the same table, and its old ordering function was removed.
- **One form per spelling, under its first analysis.** Records, reply caches and assessments are keyed by spelling, so each spelling is authored once. It is authored under the first of its tags that the earliest accepting part accepts. For písať that is the tag the plan carries, and it names the per-form report: písal under `VLesai+`, for example. Past forms are ordered by number, then gender; imperatives by number, then person; the transgressive comes last. The present slice now also yields one pair for a spelling with two present tags, which it used to author twice under the same record.
- **Coverage rows for every analysis.** `author_form.author_unit` gains `row_tags`, the tags whose coverage rows a form keeps. `author-slice` passes every tag of the form that the slice accepts (`slices.slice_tags`). `author-form`'s report keeps only its own tag, as before. All of a form's rows carry the same outcome, and `sharedWith` lists the other analyses.
- **The overview links every analysis of a shared spelling.** In `builder/scaffold/player.js`, `coversAnalysis` and `analysisKeys` match a plan to the selected form under its own tag or any of its `sharedTags`. They decide both the plan's heading and Start learning button and the picker's 'learning material' label. Legacy deck material keeps its label, and a plan without `sharedTags` behaves as before. The shipped deck's `player.js` and `bundle.js` were rebuilt with `sequence-refresh`.
- **Publication refreshes shared analyses.** `scaffold/publish.py` `merged_coverage` lets each published coverage row refresh the deck's rows of the same meaning and form whose tags it lists in `sharedWith`. Those rows take its outcome and keep their own tag and `sharedWith`. The reason: `author-form` can complete a spelling that `author-slice` published, under its representative tag or any other, and the rows of the other analyses would otherwise stay stale beside live material. Rows of other meanings and forms are kept, and per-form reports are not rewritten.
- **Named browser scenarios.** `PLAYER_BROWSER_ONLY=name,…` runs only the named scenarios of `builder/tests/player-browser.cjs`: `presentCoverage`, `sharedAnalysisUnits`, `sharedAnalyses`, `manySharedAnalyses`, `publishedMaterial`, `publishedCoverage` and `sharedCoverage`. `sharedCoverage` checks, on a published deck, that every analysis of a plan's spelling shows the deck's rows and the same outcome per meaning. Without it, every case runs, as `make -C builder test` runs them. An unknown name fails. The published-coverage checks are their own scenario, `publishedCoverage`, which also passes on a deck that holds only coverage rows.
- **A test correction.** `publishedCoverage` now copies the deck's rows out of the page's sandbox before comparing them, because Node's `deepStrictEqual` does not treat the sandbox's arrays as equal to its own. The fallback to the deck's rows became reachable once a form's shared analyses had rows without a report file of their own.

## Changed files

- `builder/slices.py`: the new slice, its predicates, its table of parts, `slice_tags` and `DESCRIPTIONS`.
- `builder/author_slice.py`: the stop message per slice; `row_tags` passed to each form.
- `builder/author_form.py`: `kept_rows` and the `row_tags` parameter of `author_unit`.
- `builder/scaffold/player.js`, and the shipped deck's `builder/demo/listening-paths/player.js` and `bundle.js`: `coversAnalysis` and `analysisKeys`, used by the word page.
- Tests:
  - `builder/tests/fixtures/later_slice_scenario.py` (new);
  - `builder/tests/fixtures/publish_deck.py` (`--slice past-imperative-transgressive`);
  - `builder/tests/slice_selection.py`;
  - `builder/tests/form_authoring.py` (`KeptRows`);
  - `builder/tests/slice_authoring.py` (`LaterSliceAuthoring`);
  - `builder/tests/player-browser.cjs`.
- `builder/scaffold/publish.py` (`merged_coverage`).
- Tests of the coverage refresh: `builder/tests/publishing.py` (`MergedCoverage`), `builder/tests/slice_authoring.py` (`SharedCoverageRefresh`), `builder/tests/fixtures/later_slice_scenario.py` (`PISAL_ROWS`, `author_form`) and `builder/tests/player-browser.cjs` (`sharedCoverage`).
- `builder/README.md`: *Author a slice with `author-slice`*, and the Report and Staged publication bullets of *Author one form with `author-form`*.

## Checks run

With fake agents and fake synthesisers (none establishes linguistic quality):
- `slice_selection` (24 tests, including two 20,000-unit shuffled paradigms, one present and one of this slice), all passed;
- `form_authoring` (6 tests, including `KeptRows` with one unit of 300 analyses and 5 meanings), all passed;
- `slice_authoring.LaterSliceAuthoring` (7 tests: eight forms in order, reports saved, one draft per spelling, all admitted, coverage rows for every analysis, the no-forms stop and the unknown-slice stop), all passed;
- `slice_authoring.SliceAuthoring.test_no_present_forms` and `test_zero_deadline`, passed;
- `publishing.MergedCoverage` (5 tests, including a 300-seed property test against an oracle and one unit of 300 analyses and 5 meanings), all passed, and the whole `publishing` module (18 tests), passed;
- `slice_authoring.SharedCoverageRefresh` (5 tests: a slice publication with every blind assessment failing, then `author-form` completing písal under `VLescm+` for meaning 1 and under `VLesai+` for meaning 2, each followed by the `sharedCoverage` browser scenario on the deck), all passed in about 70 s;
- `PLAYER_BROWSER_ONLY=sharedCoverage node builder/tests/player-browser.cjs` without a deck, passed;
- the README checks of the `author-form` and `author-slice` sections, passed;
- decks published from fixtures with `publish_deck.py`: one meaning of the infinitive (`scratch/s8-deck`), and twice `--slice past-imperative-transgressive` (`scratch/s2-deck`, `scratch/s3-deck`; písal, píš and píšuc).

Of real data and material:
- S1's read-only read of the real morphology database, which gave the eight forms above and no other past, imperative or transgressive spelling of písať. The present slice was unchanged;
- S5's toolchain check, which failed with `executable not found: codex`. Nothing else of S5 ran.

Browser checks (`player-browser.cjs`, with simulated responses and no human listening):
- the whole file against the shipped deck, before the player change;
- `presentCoverage`, `sharedAnalysisUnits`, `sharedAnalyses` and `manySharedAnalyses` against the rebuilt shipped deck;
- `publishedMaterial` and `publishedCoverage` against `scratch/s8-deck` and `scratch/s3-deck`, and `publishedCoverage` against `scratch/s2-deck`.

`SliceAuthoring`, `SlicePublish`, `SliceDeferredRender`, `authoring.AuthorForm`, `authoring.Publish` and the word-page cases of `player-browser.cjs` that cannot run alone are left to the full suite, `make -C builder test`.

The real-browser smokes (`builder/scaffold/browser_smoke.py`, `interface_smoke.py`, `word_smoke.py` and `audition_smoke.py`) are separate manual checks outside `make -C builder test`, as `builder/README.md` says; none of them ran in this issue.

## Limitations

- No real material exists until Codex is on the PATH (see the blocker above).
- The browser tests used simulated responses.
- A plan's grammar label names its representative analysis (for example `VLesai+`, first person masculine inanimate), whatever the person and gender of its sentence.
- Coverage across forms and the final whole-word report are the last slice.
