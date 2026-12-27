# Implementation plan

Status: historical plan, partly superseded. The phases below were proposed
during the documentation-only bootstrap, before any code existed. Phase 0 was
carried out through the feasibility study and experiments in
`docs/experiments/`. Repeated experiments showed poor autonomous generation
yield, so ADR-004 replaced the sequential path through phases 1–5 with an
agent-assisted authoring and learning application, and ADR-005 added adaptive
listening paths. The working application now covers parts of phases 3 and 5
for a few lemmas. The phase exit criteria remain useful quality goals, not a
current schedule; current work is tracked as issues in `mackler/earbuilder`.

## Phase 0 — requirements refinement

- Read all specifications and examples. Audit inconsistencies and assumptions.
- Discuss P0 questions with the product owner, prioritizing the construct being
  tested and acceptable evidence. Refine requirement IDs and acceptance gates.
- Propose a small experimental slice (e.g. a few semantic and inflectional
  contrasts), evaluation strategy, and technology options.
- Exit: owner-reviewed scope, decisions, evaluation rubric and approved plan.
  Stop before coding without an approved scope.

## Phase 1 — reference corpus

- Add diverse positive, negative, ambiguous and target-free controls.
- Include prior defects: lexical matching, redundant information, incorrect
  answer, invariant counterfactual, invalid mutation, production paraphrase.
- Obtain independent Slovak review and verified published seeds; define
  coverage inventory and separate development from held-out families.
- Exit: reviewed fixtures, reasons, source eligibility, acceptance rubric and
  approved evaluation thresholds for subsequent experiments.

## Phase 2 — validation engine (initial slice)

- Choose and record architecture for typed domain records and validation.
- Implement deterministic gates first with tests; introduce semantic,
  linguistic and adversarial evaluators as explicit fallible components.
- Evaluate against reviewed fixtures and report false accept/reject/uncertain,
  including held-out families. Iterate using regressions, not label weakening.
- Exit: observed evaluation meets approved thresholds and uncertain cases
  follow documented routing. No claims of guaranteed comprehension.

## Phase 3 — linguistic acquisition

- Investigate authorized dictionaries, lexical/morphological resources and
  corpora. Implement source/lexeme/sense/form representations, retrieval,
  provenance, and coverage reporting within approved usage terms.
- Test irregularities, homonyms, syncretism and missing examples.
- Exit: a small chosen lemma set has reproducible source retrieval and
  verifiable coverage accounting, including gaps.

## Phase 4 — contrastive generation

- Generate families from verified anchors; perform constrained mutations and
  generate S/Q/A variants. Retain rejected/uncertain items and explanations.
- Integrate the validation engine, measure generation yield and coverage.
- Exit: representative target forms have validated families with distractors
  and auditable provenance, or reported coverage exceptions.

## Phase 5 — speech and delivery

- Evaluate approved Slovak speech options. Generate one MP3 per exercise,
  with correct sentence order and response pause. Check audio and metadata.
- Produce a playable, randomized sample pack for owner evaluation.
- Exit: owner can complete the exercise audibly without transcripts and
  verify the expected answer after silence; required audio checks pass.

## Phase 6 — expand and evaluate mastery

- Extend paradigm and sense coverage, contexts and randomized/interleaved
  practice; run approved held-out assessments and gather learner feedback.
- Consider scheduling or speech assessment only if separately authorized.
- Exit: evidence-based coverage and quality reports, known limitations
  recorded; optional features follow their own requirements.

## Phase workflow

Read relevant specs and accepted decisions; plan a bounded slice; agree on
acceptance tests; implement incrementally; run tests and record observed
results; review changes and unresolved risks; request next-phase approval.
