# Experimental end-to-end implementation

## 1. Objective

Implement a narrowly scoped, end-to-end experimental version of the Slovak Vocabulary Builder.

The objective is to demonstrate and evaluate the complete exercise-production workflow, from the selection of a Slovak word through linguistic analysis, authentic sentence acquisition, contrastive exercise generation, adversarial validation and MP3 production.

This is a walking skeleton and research-oriented vertical slice, not a production-ready application.

The principal objective is to establish whether pedagogically valid exercises can be generated systematically, reliably and economically.

## 2. Project orientation

Read all applicable `AGENTS.md` files, project requirements, exercise theory, acceptance criteria, open questions, implementation plans, existing decision records, feasibility study reports and experimental code.

Reuse relevant existing experimental findings and implementations rather than unnecessarily repeating completed work.

Identify any contradictions between the proposed implementation and the existing requirements. Raise material unresolved questions with the product owner.

Do not silently modify or weaken the requirements.

## 3. Provisional technical decisions

For this experimental implementation, adopt the following provisional technical choices:

- Haskell as the primary implementation language.
- A local modular monolith.
- Functional core and imperative shell.
- Strongly typed representations of linguistic concepts.
- Provider-independent interfaces to external resources.
- SQLite or simple persistent manifests, choosing the simplest adequate option.
- External linguistic tools invoked through well-defined interfaces where appropriate.
- Piper for initial Slovak speech synthesis experiments.
- FFmpeg for audio assembly and MP3 encoding.
- A command-line interface.
- Git for version control.

These choices are authorized for the experimental slice, not permanently established production architecture.

Avoid unnecessary infrastructure, including microservices, distributed queues, vector databases, web interfaces and container orchestration.

Use test-driven development, property-based testing where appropriate, and established software engineering practices.

## 4. Experimental vocabulary and scope

Use the following three initial target lemmas:

| Lemma | Principal challenge |
| --- | --- |
| pod | Spatial meanings, semantic contrasts and case government |
| odmietnuť | Lexical meaning, semantic contrasts and adversarial validation |
| vziať | Irregular morphology and grammatical distinctions |

Select a small, explicitly documented subset of senses and grammatical forms sufficient to investigate the primary technical and pedagogical risks.

Do not attempt exhaustive coverage of these words in this experiment. Instead, demonstrate that coverage requirements can be represented, measured and reported accurately.

Include examples of:

- Target word in the statement.
- Target word in the question.
- Target word in the expected answer.
- Target-free distractors.
- Lexical contrasts.
- Grammatical contrasts.
- Multiple contextual realizations.
- Valid and invalid mutations.
- Correct paraphrases that do not contain the target word.

Explain the experimental purpose of each selected case.

## 5. Linguistic data acquisition

Integrate an appropriate, permitted subset of the linguistic resources investigated during the feasibility study.

Represent separately:

- Lemma.
- Lexical sense.
- Part of speech.
- Grammatical feature bundle.
- Surface form.
- Spoken realization, where known.
- Published occurrence.
- Source provenance.
- Source usage restrictions.

Distinguish a form being morphologically possible from its being attested in a published sentence.

Retain original source tags alongside normalized linguistic representations.

Do not assume that every grammatical feature combination is valid or that identical surface forms represent identical grammatical functions.

Use synthetic examples for isolated experiments where necessary, but clearly distinguish them from authenticated published examples.

Never promote a synthetic example as satisfying the published-source requirement.

## 6. Compare two exercise-generation strategies

Implement and experimentally compare the following approaches.

### Strategy A: Source-first generation

1. Select a published sentence containing the target word form.
2. Identify possible semantic or grammatical substitutions.
3. Substitute the target while preserving the remainder of the selected sentence.
4. Generate the associated statement, question and answer.
5. Generate corresponding distractors.
6. Validate the resulting exercise family.

### Strategy B: Contrast-first generation

1. Identify a meaningful semantic or grammatical distinction involving the target word.
2. Identify information that could distinguish the alternatives.
3. Construct a candidate information-dependent question.
4. Search for authentic published sentences supporting that contrast.
5. Construct the corresponding exercise family.
6. Validate the resulting exercise family.

Both strategies must comply with the existing requirements concerning published sources and single-word substitution.

Compare their effectiveness using the same target senses and forms, equivalent resource constraints and documented retrieval and generation budgets.

Investigate whether contrast-first retrieval improves the proportion of authentic sentences that support useful exercises.

For every attempted contrast, preserve the original sentence, selected target occurrence, mutation, resulting sentences and validation outcomes.

Record unsuccessful attempts, not just successful exercises.

If grammatical agreement or case government prevents literal single-word substitution, record the failure. You may experimentally investigate minimal grammatical repairs as a separately labeled alternative, but do not count them as compliant without product-owner approval.

## 7. Exercise generation

Generate contrastive exercise families consisting of:

- A target-bearing exercise.
- One or more meaningful contrasted variants.
- Target-free distractors where appropriate.
- The associated statements, questions and answers.
- Explicit target and grammatical competency metadata.
- Source provenance.
- The rationale for the contrast.
- Possible semantically acceptable alternative answers.

Prefer questions whose correct answers depend on the meaning or grammatical information encoded by the target.

Do not optimize merely for grammatical sentences, fluent answers or superficial linguistic plausibility.

For productive exercises, distinguish:

1. Whether an answer demonstrates semantic understanding.
2. Whether an answer contains the intended target word.
3. Whether the intended inflected form is correctly produced.

Do not treat a semantically correct paraphrase as necessarily incorrect.

## 8. Deterministic and AI-assisted validation

Implement a validation framework that distinguishes:

- Deterministic acceptance or rejection.
- Probabilistic linguistic judgments.
- Inconclusive results.
- Independent review decisions.

Use deterministic processing wherever it provides reliable results, including:

- Structural validation.
- Target occurrence and placement checking.
- Morphological lookup.
- Literal mutation verification.
- Source provenance checking.
- Detection of unchanged answers.
- Coverage accounting.

Investigate AI-assisted validation for:

- Naturalness and grammaticality.
- Semantic answerability.
- Information dependency.
- Redundant contextual information.
- Answer leakage.
- Alternative interpretations.
- Semantic equivalence of answers.
- Adversarial shortcut detection.

The validator must actively attempt to find ways to answer an exercise correctly without understanding the intended target.

In particular, test for:

- Lexical matching between statements and questions.
- Matching shared roots despite different inflections.
- Information supplied by other clauses.
- Predictable affirmative or negative answers.
- Superficial morphological or syntactic clues unrelated to the intended competency.
- World-knowledge shortcuts.
- Repeated exercise-family patterns.
- Unintended cues introduced by audio synthesis.

Use the existing reference corpus and add regression fixtures for newly discovered defects.

Distinguish warnings and heuristic signals from established violations. A lack of detected defects does not establish exercise validity.

Separate development examples from held-out evaluation examples. Do not use held-out judgments to optimize the same evaluation run.

Do not treat agreement between generator and validator models as independent evidence of correctness.

If approved live AI inference is unavailable, implement the provider interfaces and use recorded or manually constructed responses for integration testing. Clearly identify any resulting limitation: simulated inference demonstrates plumbing, not generation or validation quality.

## 9. Independent review

Prepare a review mechanism that allows a human reviewer to evaluate exercise validity without first seeing the generator's reasoning, validator verdict or proposed answer.

Present the statement and question first, collect or record the reviewer's possible answers, and only then reveal the proposed answer.

Ask the reviewer to assess:

- Grammatical correctness.
- Naturalness.
- Semantic correctness.
- Target necessity.
- Shortcut availability.
- Counterfactual sensitivity.
- Correctness of the intended grammatical form.
- Acceptable alternative answers.
- Conversational relevance.

Support pass, fail and inconclusive decisions for individual acceptance criteria.

Record disagreements between automated and independent judgments.

Report the observed denominators for false acceptances, false rejections and inconclusive decisions.

If no independent reviewer is available, do not claim that validator accuracy has been established.

## 10. Audio generation

Generate one MP3 per eligible review exercise using Piper and FFmpeg.

The audio sequence must be:

1. Spoken statement.
2. Spoken question.
3. Configurable response silence.
4. Spoken model answer.

Generate audio only after the required text validation gates have been satisfied, except for explicitly labeled audio experiments.

Ensure that the target-bearing exercises and distractors use comparable speech synthesis parameters.

Do not inadvertently emphasize target words or create predictable audio cues.

Verify:

- MP3 readability and decodability.
- Correct utterance order.
- Presence and duration of the response interval.
- Non-silent answer audio.
- Correspondence between audio and exercise metadata.

Provide a shuffled listening-review pack so the product owner can assess intelligibility, pronunciation, naturalness, prosody, response duration and exercise usefulness without seeing the transcripts beforehand.

Successful encoding and playback alone do not establish linguistic audio quality.

## 11. Coverage reporting

Maintain separate coverage accounting for:

- Morphological inventory coverage.
- Published occurrence coverage.
- Candidate exercise coverage.
- Validated pedagogical coverage.
- Rendered audio coverage.
- Independently reviewed audio coverage.

Report coverage by lemma, sense, grammatical feature bundle, surface form, exercise placement and contextual variation.

Avoid double-counting syncretic forms as independently distinguishable acoustic forms.

Explicitly report missing, ambiguous, inapplicable, rejected and unresolved coverage cells.

## 12. Experimental measurements

Collect measurements sufficient to evaluate the practical feasibility of both generation strategies.

At a minimum, record:

- Number of requested forms.
- Number of published occurrences retrieved.
- Number of candidate source sentences examined.
- Number of attempted substitutions.
- Number of grammatically valid substitutions.
- Number of answer-changing substitutions.
- Number of generated exercise families.
- Number and reasons for deterministic rejections.
- Number and reasons for semantic rejections.
- Number of inconclusive decisions.
- Number of independently accepted exercises.
- Number of generated distractors.
- Generation and validation processing times.
- External model usage and actual costs, if applicable.
- Audio synthesis time.
- Human review time.

Calculate:

- Source sentence utilization rate.
- Mutation success rate.
- Candidate exercise acceptance rate.
- Reviewed exercise acceptance rate.
- Cost per independently accepted exercise.
- Time per independently accepted exercise.

Report raw counts alongside percentages.

When a denominator is zero or independent evidence is unavailable, report the corresponding metric as undefined or unmeasured.

Do not generalize small or selectively sampled experimental results to the entire Slovak language.

## 13. Reliability and reproducibility

Demonstrate that the experiment can:

- Resume after interruption.
- Avoid unnecessary repeated retrieval or synthesis.
- Preserve rejected candidates for investigation.
- Associate each artifact with its source, configuration and validation history.
- Handle malformed external tool output.
- Handle failed or timed-out external processes.
- Prevent duplicate exercise identities.
- Reproduce deterministic transformations.

Record external tool versions, dataset versions, checksums, relevant model configurations and prompt versions.

Preserve actual generation outputs where permitted, since version pinning alone does not guarantee reproduction of probabilistic results.

Protect credentials and respect source usage restrictions.

## 14. Deliverables

Produce:

1. A functioning experimental Haskell CLI.
2. Typed linguistic and exercise domain representations.
3. Minimal adapters for the selected linguistic and audio resources.
4. Implementations of both exercise-generation strategies.
5. Exercise validation and adversarial testing mechanisms.
6. Automated tests and updated regression fixtures.
7. A persistent experimental exercise and evidence corpus.
8. Coverage and experimental measurement reports.
9. Randomized MP3 listening-review packs.
10. Reproducible execution instructions.
11. An experiment report under `docs/experiments/`.
12. Proposed updates to architectural decisions and unresolved requirements.

Clearly distinguish reusable implementation code from temporary experimental scripts.

## 15. Scope restrictions

Do not implement:

- A graphical or web interface.
- User accounts.
- Automatic speech recognition or pronunciation grading.
- Spaced repetition scheduling.
- Comprehensive Slovak vocabulary coverage.
- Distributed services.
- Production deployment infrastructure.

Do not undertake a broad refactoring of the repository unrelated to this experiment.

Do not incur financial costs, introduce paid providers, transmit restricted corpus material or bypass source access restrictions without approval.

Do not alter the project's pedagogical acceptance criteria merely to obtain successful experimental results.

## 16. Execution process

Begin with a read-only preflight.

Present:

- Your understanding of the approved experimental scope.
- Existing components that can be reused.
- The proposed implementation plan and repository changes.
- Remaining blocking product questions.
- Required permissions and external services.
- Experimental sample sizes and stopping conditions.
- Proposed tests.
- Anticipated costs and resource requirements.

Obtain approval before proceeding with material unresolved decisions or new external expenditures.

Once the plan is approved, implement the vertical slice incrementally using test-driven development.

Maintain a record of actual experimental outcomes and newly discovered risks throughout the work.

Do not postpone the entire validation effort until after exercise generation has been implemented.

## 17. Completion and final report

Conclude the experiment with a factual report addressing:

1. Whether the end-to-end workflow functioned.
2. Which requirements were demonstrated, partially demonstrated or not demonstrated.
3. Which exercise-generation strategy performed better, within the measured experiment.
4. Which linguistic resources proved sufficient or insufficient.
5. Which automated validation techniques were useful.
6. Which defects remained undetectable or difficult to assess.
7. Whether Haskell introduced any material implementation limitations.
8. Whether local speech synthesis appears suitable, subject to listening review.
9. The observed yield and cost of acceptable exercises.
10. Remaining risks and methodological questions.
11. Recommendations for the next development phase.

A negative or inconclusive experimental result is acceptable if it is supported by evidence and identifies the relevant limitations.

Do not declare the production architecture or exercise-generation methodology validated merely because the software ran successfully.

Stop after completing the experimental implementation, reporting the results and preparing the listening-review materials. Await product-owner approval before progressing to production development.
