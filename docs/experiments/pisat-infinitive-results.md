# Learning material for písať's infinitive: authoring pipeline results

Issue #10, the first slice of #5. This report is the implementer's. It covers the authoring pipeline for the single spelling *písať* (`VIe+`) across the five meanings of `data/senses/pisat.json`.

## Outcome: the pipeline is in place, the real material is not yet produced

`builder/vocab author-form písať písať VIe+` drives the whole slice: sources, Codex drafting with ADR-008 modification, the mechanical gates, two independent Claude Code assessments per group, cached Regulus audio at each speed, staged publication into the player and the report. It ran end to end against the fake agents and fake synthesisers in a copy of the shipped deck. The player and its browser harness accepted the output: the report, `coverage.json`, `audio.json` and `bundle.js`.

**Blocker: no real material was produced.** On 31 Dec 2026 `python3 builder/scaffold/check_toolchain.py` printed `executable not found: codex`. Commit 9732f39 installs Codex 0.155.1 in `container/Dockerfile` (ADR-012), but the running container predates a rebuild. The plan makes a missing tool a blocker, so `author-form` sent no request to Codex or Claude Code, and the shipped deck holds no písať plan. The only Codex in the container is Interloq's own reviewer copy. It was not used as a substitute. The fakes were never used for real material.

Not produced, therefore:
- the meanings' statuses and bases (verbatim, modified or none);
- exhausted groups and their assessors' reasons;
- remaining meanings and their reasons;
- provider failures;
- request counts.

The shipped word overview shows no coverage rows for písať yet, and `word_smoke.py --only pisat-shipped` reports `skipped, no published material for písať`.

**To produce the material**, rebuild the image (see builder/README.md, *Rebuilding the image*), check that `check_toolchain.py` prints `toolchain ok`, and follow S23 of the plan, which is S9's procedure with integer timeouts:
1. the startup measurement;
2. one `author-form … --sense N --request-timeout T --deadline-seconds 1140` per meaning, repeated until its report shows `deferred: false`, where T is the integer given under *Request durations* below;
3. `timeout 1170 builder/vocab author-form písať písať VIe+ --replay-only --deadline-seconds 1140 --publish builder/demo/listening-paths`, repeated while `renderDeferred` is true.

## Measurements on the real sources

- **Sources.** Fetched into `data/`:
  - the Slovak Morphological Database 2015-02-05;
  - the UD Slovak-SNK r2.15 train, dev and test splits;
  - Lili (piper-voices revision 6f75de4…);
  - Regulus (revision c0f0aad…).

  The real `data/senses/pisat.json` parses into five meanings, edition *Slovník súčasného slovenského jazyka … JÚĽŠ SAV*. The morphology yields 15 practice units for písať, the infinitive `VIe+` among them.
- **Candidates.** The treebank holds 34 sentences of písať. The candidate pools are:

  | Meaning | Candidates | Closeness 0 (contain *písať*) | Closeness 1 (another form) |
  |---|---|---|---|
  | 1 | 43 | 10 | 28 |
  | 2 | 35 | 7 | 25 |
  | 3 | 40 | 8 | 29 |
  | 4 | 37 | 8 | 26 |
  | 5 | 37 | 7 | 27 |

  The closeness-0 sentences include treebank sentences, which carry no meaning label. Whether one of them carries a given meaning is the drafter's statement and the assessors' judgment.
- **Startup overhead O.** `author-form písať písať VIe+ --sense 3 --request-timeout 1140 --deadline-seconds 1140` exited 0 after **47.9 s**. It started no request (`deferred: true`, `requests.total: 0`). O covers reading the senses file, two passes over the morphology database and the three treebank splits, plus the report. R = floor(1140 − 2·O) = 1044 s.
- **Request durations.** Not measured, for either provider, because of the blocker. T is therefore undetermined. T = min(R, ceil(3 × the largest measured duration)), and T = R when no request was measured; `--request-timeout` accepts only an integer. An R below 1 would be a blocker, because no request could then start within the deadline.
- **Regulus.** One real synthesis of *písať* took 18.7 s (normal), 14.5 s (slow) and 14.6 s (slow with pauses) on this machine, including loading the model. Publishing a few dozen texts at three speeds will take several 1140 s commands. The render budget defers and resumes from the cache, so the loop ends.

## Assumptions for the owner to overrule

- All five meanings of `data/senses/pisat.json` are attempted for the infinitive; none is marked out of scope. The file's own examples show the bare infinitive in meanings 1, 3 and 4. Meanings 2 and 5 have infinitive phrases but finite examples, which is the ADR-008 modified-sentence case.
- A group that review failed (`not-admitted`) is not redrafted either. The owner's reasoning against papering over a linguistic problem with more model output applies to it as much as to an exhausted group.
- An abstention and a final gate failure are frozen like a plan: `author-form` never redrafts that meaning. Redrafting is the owner's deliberate step, and deleting the record alone does not give a new draft (see the README).

## Further choices made in implementing

- **`coverage.json`** is keyed by lemma, `{lemma: coverage}`. Rows of other meanings, forms and tags of the lemma are kept when one form is published. `LESSONS.coverage['písať']` therefore equals the report's coverage.
- **`--sense N`.** A run with `--sense N` reports only the selected meanings. A run without it reports all five.
- **Published recordings keep their audio.** When new plans share a text with the deck, such as *Áno.*, the deck's existing Lili and Regulus recordings of that text are kept, so published paths keep their recordings and complete-exercise files.
- **Parallel work.** `package.full_audio` assembles complete-exercise files in parallel. `regulus_render` renders one new text at a time with either synthesiser; the external synthesis process still runs the three speeds of one text side by side. Outputs are unchanged. The first text always starts, and each later text starts only within the render budget's allowance.
- **Treebank dates.** A treebank sentence's retrieval date is the date its file was written, which `source_data.py` does when it downloads it. A hand-imported sentence has no recorded retrieval date and keeps an empty one.

## Corrections after the work review

- **Progress kept across publication.** The bundle records `identity` and the `lineage` of earlier revisions, and the player migrates learning history by plan name, preparation and group `reviewId`; a republished plan keeps its place in `sequences.json`. The shipped deck's `progressVersion` is unchanged.
- **Stored assessment-failure reasons.** A group's stored assessment failure, not a later deferral, supplies its reason in the report and the published coverage until a retry resolves it.
- **Imported dictionary examples and `setAside`.** Unlabelled imported dictionary examples reach drafting for every meaning; imports of closeness 3 are listed in the report's `setAside[]` and not sent to Codex.
- **Per-text Regulus admission and closed descriptors.** Each new text is admitted by its own budget check with either synthesiser, and every temporary WAV descriptor is closed at once.
- **The deck lock.** A publication holds an exclusive lock on the deck directory from its first read through its commit.
- **Removal of stale staging directories only.** Only `.publish-<pid>` directories of ended processes are removed, so a sibling deck's live publication keeps its staging directory.
- **The interrupted-commit report.** A failed move during the commit is reported as `publication interrupted during its commit`; rerunning the same command completes the deck.

The Codex blocker still held on 1 Jan 2027: `check_toolchain.py` again printed `executable not found: codex`, so no request was sent and the shipped deck still holds no písať material.

## Corrections after the second work review

- **The legacy history key kept.** Publication, `sequence-refresh` and voice installation keep the previous bundle's legacy history key (`priorVersion`) in `lineage`, with its plan identities, so history stored only under it is carried over.
- **The deck lock for every writer.** `sequence-refresh`, voice installation and `scaffold/synthesize.py` hold the deck lock from their first read through their last write; a structural check (`tests/deck_writers.py`) holds their entry points and the publication's to one lock template.
- **Shared recordings kept.** Voice installation keeps the recordings of texts that plans it no longer covers share with plans it covers, and assembles the covered plans' complete exercises from the recordings their segments play.
- **Unadmitted saved assessments refused.** The player opens a plan's preparation, with the notice that review is pending, instead of a saved assessment, question or task step, or decision of a group that review no longer admits.
- **Stored assessment failures tied to their assessor.** A stored failure records its assessor and is cleared once that assessor's assessment completes or is abandoned, so a later assessor's deferral neither reports nor keeps it.

The Codex blocker still held on 1 Jan 2027 after these corrections: `check_toolchain.py` printed `executable not found: codex`, so no request was sent and the shipped deck still holds no písať material.

## Corrections after the third work review

- **Saved decisions checked before they are followed.** Continue learning checks a saved decision's own group, and the group it recommends, before following it. A refused resumption opens the plan's preparation with the notice that review is pending.
- **Carried-over history kept when storage is full.** A failed save of migrated history keeps it for the visit and leaves the earlier revision's key to be migrated again. The save-failure warning has its own line on the page, which no other notice replaces, until a save succeeds.
- **Integer timeouts in the instructions.** The instructions for producing the material follow S23's integer R and T.

The Codex blocker still held on 1 Jan 2027 after these corrections: `check_toolchain.py` printed `executable not found: codex`, so no request was sent and the shipped deck still holds no písať material.

## Checks run

Every check ran with fakes; none established linguistic quality. All passed:
- focused unit tests: `paradigm_inventory`, `web_cache`, `coverage_report`, `assessments`, `agent_boundary`, `draft_gates`, `regulus_render`, `voice_preview`, `authoring`, `receipt_identity`, `paths`, `visual_practice` and `words`;
- `policy-browser.cjs`, and `player-browser.cjs` against both the shipped deck and a fake-published copy;
- the `word_smoke.py` scenarios `otvorit`, `pisat-lookup`, `pisat-infinitive` (at 1280 and 375 px), `progress-kept`, `legacy-progress-kept`, `history-unsaved` (at 1280 and 375 px) and `pisat-shipped` (skipped, as above);
- the S8 integration check: a fresh fake-published deck, a `--replay-only` republish with `requests.total == 0` and `renderDeferred: false`, and a byte-identical deck afterwards.

`builder/tests/authoring.py` now takes about five minutes, because its publishing scenarios render audio through ffmpeg.

Model review stays provisional, and the browser checks used simulated responses. Your listening is the real check, once real material exists.
