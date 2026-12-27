# Implementation milestone: Experimental Slovak Vocabulary Builder

## 1. Objective

Implement the first usable experimental version of the Slovak Vocabulary Builder.

Consolidate the successful components, linguistic research, construction strategies and validation procedures developed in the preceding experiments into a coherent application.

The application is intended exclusively for the product owner's personal use.

Do not postpone implementation until reliable autonomous exercise generation has been demonstrated.

Instead, build an application that facilitates intelligent exercise construction, iterative repair, independent evaluation, personal vocabulary learning and continued experimental improvement.

The application should initially function as an intelligent exercise-authoring assistant, with progressively increasing automation as justified by evidence.

## 2. Review existing project resources

Before implementing, inspect the existing repository, requirements, architectural decisions, experimental code, test fixtures and research results.

Pay particular attention to:

- The linguistic source feasibility studies.
- The morphological analysis and enumeration experiments.
- The walking-skeleton implementation.
- Dictionary-guided source retrieval.
- Exercise construction from original Slovak dramatic sources.
- Visual and multimodal exercises.
- The existing audio-generation pipeline.
- `docs/research/exercise-construction-strategy-catalogue.md`
- `docs/research/exercise-failure-mode-catalogue.md`

Reuse or consolidate existing successful components where practicable.

Do not unnecessarily reimplement functionality already demonstrated.

Identify which existing components are experimental, reusable, incomplete or unsuitable for integration.

## 3. Fundamental pedagogical clarification

The primary objective is lexical comprehension through listening.

Purely morphological or grammatical exercises are permitted exceptions, not the default.

The product owner has clarified that exercises are deliberately constructed in groups, including target-bearing exercises, controlled lexical variants and unrelated distractor exercises.

The exercise group is a fundamental unit of pedagogical construction and validation.

An individual exercise need not be immune to every possible guessing strategy.

Instead, the group should contain exercises that cause identified nonsemantic answering strategies to fail.

For example:

- A learner who always answers affirmatively should encounter questions requiring negative answers.
- A learner who selects the first-mentioned entity should encounter exercises where another entity is correct.
- A learner who relies on lexical repetition should encounter exercises where that strategy identifies an incorrect answer.
- A learner who memorizes an image–answer association should encounter different questions concerning the same image.
- A learner who associates the sound of a target word with a fixed answer should encounter different situations requiring different answers.
- A learner who assumes every question concerns the target word should encounter unrelated exercises.
- A learner who uses grammatical information without understanding lexical meaning should encounter lexical contrasts with matching grammatical features.

The objective is not merely to include random incorrect alternatives.

The objective is to construct targeted distractor exercises that expose and defeat plausible comprehension-bypassing strategies.

Do not reject an otherwise useful exercise solely because an isolated shortcut could answer it correctly, if the complete exercise group demonstrably defeats that shortcut.

Nevertheless, retain individual requirements for grammatical correctness, semantic validity, answerability and source fidelity.

An invalid individual exercise does not become valid merely by appearing in a good group.

## 4. Distinguish semantic reasoning from guessing

A learner may correctly infer an answer from the meaning of a single word.

That is not inherently a defect. It may constitute precisely the lexical comprehension being taught.

Distinguish between:

- Understanding the lexical meaning and applying it appropriately.
- Recovering the answer through unrelated contextual information.
- Recognizing grammatical features without understanding lexical meaning.
- Memorizing an arbitrary association between a sound and an answer.

The last situation cannot always be distinguished from genuine comprehension using an individual exercise.

Construct independent variations across exercise groups to distinguish these behaviours.

Update the construction-strategy and failure-mode catalogues to reflect this clarification.

Preserve previous contradictory findings and historical evidence, identifying where an evaluation criterion has been revised.

## 5. Exercise-group data model

Establish a strongly typed representation of the pedagogical relationships among exercises.

Distinguish at least:

### Target specification

- Lemma.
- Intended lexical sense.
- Exact inflected form.
- Applicable grammatical features.
- Intended linguistic competence.

### Individual exercise

- Spoken statement.
- Spoken question.
- Correct spoken answer.
- Acceptable alternative answers.
- Response-pause configuration.
- Optional visual context.
- Published-source provenance.
- Target-word placement.

### Controlled contrast family

- Original target-bearing exercise.
- Strict lexical-substitution variants.
- Relevant semantic and grammatical distinctions.
- Invariants preserved across variants.
- Expected answer changes.
- Independently varied contextual associations.

### Exercise group

- One or more related contrast families.
- Additional independently sourced examples.
- Target-free distractor exercises.
- Context-order variations.
- Visual variations.
- Identified guessing strategies.
- Counterexamples to those guessing strategies.
- Overall validation evidence.

### Learning deck

- Shuffled or scheduled exercises drawn from multiple groups.
- Learning progress.
- Previously encountered exercises.
- Pending exercises.
- Review results.
- Generalization assessments.
- Outstanding vocabulary coverage.

Do not assume that these conceptual entities necessarily require separate database tables.

Choose concrete storage representations appropriate to the initial implementation.

## 6. Guessing-strategy representation

Develop a representation of plausible comprehension-bypassing strategies.

Examples include:

- Always answering affirmatively.
- Always answering negatively.
- Selecting the first-mentioned entity.
- Selecting the last-mentioned entity.
- Selecting the most visually salient object.
- Selecting an entity based on colour or position.
- Matching repeated words or lexical roots.
- Selecting an answer using grammatical agreement alone.
- Selecting the most probable answer using general knowledge.
- Reusing a memorized answer associated with a sound.
- Reusing a memorized answer associated with an image.
- Assuming an exercise must concern the target word.
- Exploiting predictable exercise structure or metadata.

Investigate representing an individual guessing strategy as a partial solver that can return:

- A predicted answer.
- Several possible answers.
- No answer.
- An uncertain prediction.

Where practicable, implement deterministic solvers for simple strategies.

Use intelligent semantic evaluation for more complex strategies.

Do not pretend that every possible learner shortcut can be enumerated or implemented.

## 7. Exercise-group adversarial validation

For each exercise group, record the guessing strategies against which it has been tested.

Determine whether each tested strategy can consistently recover correct answers across the group without the intended lexical comprehension.

For each detected vulnerability, attempt to construct one or more exercises that defeat the vulnerable strategy.

A successful counterexample is an exercise for which the tested shortcut predicts an incorrect answer or cannot determine the answer, while the intended comprehension supports the correct answer.

Distinguish a demonstrated incorrect prediction from abstention. An abstaining shortcut is not equivalent to one forced to answer incorrectly.

Do not rely on a single alternative or distractor to defeat all guessing strategies.

Investigate combining several complementary exercise families and controls.

Where appropriate, independently vary:

- Target lexical item.
- Target inflected form.
- Contextual facts.
- Fact order.
- Association of facts with entities.
- Visual arrangement.
- Irrelevant visual properties.
- Question construction.
- Answer content.
- Presence or absence of the target word.
- Published-source sentence.

Do not introduce artificial correlations that make the target-bearing exercises recognizable as a class.

Record which identified vulnerabilities have been addressed and which remain unresolved.

Distinguish:

- An invalid individual exercise.
- A valid exercise with an individual vulnerability.
- A vulnerability mitigated at group level.
- An unresolved group-level vulnerability.

## 8. Distractor construction

Treat distractors as purposeful pedagogical controls.

A distractor exercise should be valid and meaningful in its own right.

Construct distractors that:

- Do not contain the target word where required.
- Resemble the surrounding exercises in complexity and presentation.
- Do not disclose their status as distractors.
- Require different answers when a known guessing strategy would otherwise predict the same answer.
- May reuse contexts or pictures with different questions.
- Test comprehension of surrounding vocabulary and linguistic information where appropriate.

Do not count merely unrelated exercises as evidence that a specific guessing strategy has been defeated.

Record the purpose of each targeted distractor in the private authoring and validation data.

Do not expose this information to the learner during exercise presentation.

## 9. Learning and assessment objectives

Distinguish the objectives of different exercises and exercise groups.

These may include:

- Initial comprehension of a lexical meaning.
- Recognition of that meaning in different contexts.
- Recognition of particular inflected forms.
- Comprehension of complex naturally occurring Slovak sentences.
- Discrimination between different senses.
- Joint lexical and grammatical comprehension.
- Spoken lexical retrieval.
- Generalization to previously unheard sentences.

An individual exercise need not accomplish every objective.

The learning deck should provide complementary evidence across multiple exercises.

Preserve lexical comprehension as the dominant objective.

Track purely morphological exercises separately and require an explicit pedagogical justification for them.

Do not treat successful completion of one exercise as proof of mastery.

## 10. Source architecture

Implement replaceable interfaces for linguistic sources.

Retain the product owner's designated priorities:

- `https://slovnik.juls.savba.sk/`
- Slovak National Corpus.
- `https://korpus.juls.savba.sk/`
- Krížom-krážom textbooks and associated materials.
- `https://slovniky.lingea.sk/`
- `https://slovake.eu/`
- Original Slovak radio drama scripts.
- Original Slovak theatrical plays.
- Original Slovak cinema and television screenplays.
- Supplementary original Slovak literature and journalism.

Exclude closed captions, translated subtitles, foreign-production dubbing scripts and television interview transcripts.

Support ordinary unannotated Slovak text as an input source.

Reuse existing local annotation tools where appropriate.

Support dictionary-guided retrieval using incomplete usage examples, phrases, collocations and grammatical constructions.

Do not require every source adapter to be implemented at this milestone.

Implement enough source integration to make the application useful, while preserving a clear path towards the remaining priority sources.

Support authorized manual import or entry of published examples where automated retrieval is unavailable.

Preserve original published wording, edition, locator, linguistic interpretation and transformation history.

Treat unavailable source access as an explicit operational limitation rather than silently substituting synthetic examples.

Do not design for commercial distribution or public redistribution, neither of which is an intended use.

Respect applicable source access restrictions and terms.

## 11. Morphological coverage

Reuse the existing Slovak morphological resources.

Represent:

- Lemmas.
- Parts of speech.
- Applicable grammatical feature combinations.
- Surface forms.
- Syncretic forms.
- Analytic constructions.
- Sense-specific restrictions.
- Missing or unresolved analyses.

Track separately:

- Forms identified by the morphological inventory.
- Forms attested in published sources.
- Forms with lexical-comprehension exercises.
- Forms covered only by grammatical exceptions.
- Forms with jointly validated exercises.
- Forms reviewed by the product owner.
- Forms still requiring exercises.

Do not silently declare a paradigm complete merely because all distinct spellings have been encountered.

Do not treat missing corpus examples as proof that a grammatical form is impossible.

## 12. Intelligent construction workflow

Implement a workflow that supports intelligent exercise construction according to the strategy catalogue.

The workflow should allow:

1. Entry of a target word.
2. Inspection of applicable senses and inflected forms.
3. Retrieval or manual acquisition of candidate published sentences.
4. Selection of promising source constructions.
5. Selection of construction strategies.
6. Nomination of lexical contrasts.
7. Construction of exercise families.
8. Construction of targeted distractors.
9. Mechanical validation.
10. Semantic and adversarial evaluation.
11. Diagnosis of failures.
12. Repair or replacement of defective candidates.
13. Independent final validation.
14. Media rendering.
15. Exercise-group assembly.
16. Addition to the personal learning deck.

Permit the intelligent generator to reconsider earlier decisions.

For example, a failed exercise may require a different lexical contrast, a different source, a different context or a different presentation modality.

Do not implement generation as an inflexible sequence of irreversible transformations.

Use bounded generation and repair budgets.

Preserve explicit stopping conditions and reasons for abstention.

## 13. Construction-strategy catalogue integration

Use the existing strategy catalogue to guide intelligent generation.

Represent active strategies, stable identifiers, applicability criteria and maturity levels.

Do not require every strategy to be operationally implemented.

A strategy may initially be available as:

- Documentation guiding an intelligent agent.
- A reusable authoring prompt.
- A partially automated construction procedure.
- A deterministic implementation.
- A combination of these.

Do not encode speculative linguistic rules as established facts.

Prefer an extensible interface that allows new strategies to be incorporated independently.

Use the failure-mode catalogue to guide validation and repair.

Add stable references from exercise candidates and validation records to the relevant catalogue entries.

## 14. Agent-assisted generation

Design the intelligent generator as a replaceable component.

Support an initial workflow in which a capable language model or coding agent performs semantic decisions while the application implements deterministic infrastructure.

Investigate how Codex or another approved language-model interface can participate in this workflow.

A separately billed API integration must not be a prerequisite for the initial application.

It should be possible, where practicable, for an agent to receive a structured construction request and return structured exercise proposals through a local interchange mechanism.

Keep agent outputs untrusted until validated.

Provide versioned schemas and useful validation errors for malformed proposals.

Record the generator configuration and relevant experimental provenance where available.

Do not claim that replaying previously generated exercise data demonstrates autonomous generation.

## 15. Strict source preservation

Preserve all established requirements.

At least one target-bearing sentence must be based on published Slovak linguistic material.

Prefer authoritative dictionary examples.

Generating a grammatical question from a published declarative sentence is encouraged when it retains the exact target word-form and preferably changes few other words.

Record the original published sentence and the interrogative transformation separately.

For strict lexical variants, retain the surrounding words of the selected sentence unchanged while substituting the target word.

Distinguish permitted changes to the other exercise sentences from prohibited additional changes to the selected sentence.

Preserve the original construction, natural complexity and intended meaning wherever practicable.

Implement deterministic checks for applicable literal invariants.

Do not use token overlap alone as proof of semantic or syntactic fidelity.

## 16. Independent final evaluation

Distinguish development-stage repair and final independent evaluation.

The final evaluator should not be the same context directly responsible for authoring and refining the candidate.

Freeze final candidates before evaluation.

Record unaided answers before revealing answer keys and generator rationales.

Evaluate individual validity and group-level resistance to guessing separately.

Include:

- Grammar.
- Naturalness.
- Contextual meaning.
- Answer correctness.
- Acceptable alternative responses.
- Target-word necessity.
- Source fidelity.
- Contrast validity.
- Visual clarity.
- Group-level resistance to identified guessing strategies.
- Distractor effectiveness.

Record uncertainty and disagreements.

Distinguish mechanical checks, model assessments, human assessments and learner-performance evidence.

Do not automatically equate independent model approval with independently established pedagogical validity.

Support human review without requiring a human reviewer to be available during implementation.

## 17. Exercise playback

Implement a minimal practical playback mechanism.

Each exercise retains the established spoken sequence:

1. Statement.
2. Question.
3. Response pause.
4. Correct answer.

Make the response interval configurable.

Reuse the existing local Slovak speech synthesis and MP3-generation pipeline.

Support:

- Individual MP3 files.
- Audio-only exercise groups.
- Picture-dependent exercises.
- Complementary audiovisual exercises.
- Shuffled exercise presentation.
- Preservation of learner-facing anonymity concerning target, original, variant and distractor status.

Do not expose answer-bearing metadata in filenames, picture descriptions, ordering or presentation labels.

Keep authoring information and answer keys separate from the learner's initial presentation.

A simple local HTML interface is acceptable.

Do not build an elaborate production graphical interface before establishing the usefulness of the workflow.

## 18. Learning progress and review

Provide a basic means of recording:

- Exercise completion.
- The learner's actual answer, where practicable.
- Correctness.
- Uncertainty.
- Failure to understand the spoken material.
- Possible guessing shortcuts.
- Pronunciation or naturalness concerns.
- Desired exercise modifications.

Distinguish unavailable assessment from an incorrect answer.

Automatic speech recognition is not required for this milestone.

Manual self-assessment is acceptable.

Design the data model so that subsequent speech recognition and spaced-repetition scheduling can be integrated without requiring major architectural changes.

Do not implement a sophisticated adaptive learning algorithm prematurely.

## 19. Technical architecture

Proceed provisionally with the previously investigated local modular Haskell architecture.

Prefer:

- Strongly typed domain models.
- Pure functions for deterministic construction and validation operations.
- Explicit effects for source access, persistence, language-model interaction and media generation.
- Replaceable external adapters.
- Local execution under GNU/Linux.
- Reproducible builds.
- Free and open-source software where practicable.
- Minimal recurring monetary costs.
- Clear error handling.
- Automated tests.
- Small independently testable modules.

Reuse Python or other external tools for linguistic annotation and media-related operations where this provides practical advantages.

Do not reimplement established NLP tools merely to preserve language uniformity.

Use SQLite or a simpler persistence mechanism according to demonstrated requirements.

Avoid unnecessary distributed services, complex deployment infrastructure and premature optimization.

Document consequential architectural decisions in ADRs.

## 20. Initial vertical slice

Implement a complete, usable vertical slice rather than a broad collection of disconnected infrastructure.

The user must be able to:

1. Enter a Slovak word.
2. Inspect its available morphological inventory.
3. Select an inflected form and intended sense.
4. Retrieve or import published source examples.
5. Request or provide intelligent exercise proposals.
6. Create a controlled contrastive family.
7. Add targeted distractor exercises.
8. Perform mechanical and adversarial checks.
9. Revise defective exercises.
10. Record independent evaluation.
11. Generate MP3 files and associated pictures where applicable.
12. Assemble an exercise group.
13. Play the resulting shuffled exercises.
14. Record learning and review observations.
15. Inspect remaining coverage gaps.

Use a small number of representative words to demonstrate the end-to-end workflow.

At least one demonstration must test lexical comprehension rather than morphology alone.

Where existing accepted or provisional families are reused, label them accurately and construct additional counterexamples to identified group-level guessing strategies.

The implementation must remain useful even when a generation attempt produces no acceptable exercise.

## 21. Acceptance criteria

The milestone is complete when:

- The application can be built and run on the supported GNU/Linux environment.
- A selected Slovak word can be processed through the complete authoring and playback workflow.
- Published-source provenance and exact target forms are preserved.
- Individual exercises and exercise groups have explicit typed representations.
- Controlled lexical variants and targeted distractors can be recorded together.
- At least several simple guessing strategies are executable as validation probes.
- A demonstration group shows how exercises defeat an identified shortcut that succeeds on some individual exercises.
- Mechanical validation rejects representative invalid constructions.
- Group-level vulnerabilities are reported explicitly.
- Exercises can be repaired without losing their history.
- Independent evaluation records are distinguishable from generator judgments.
- MP3s and optional pictures can be rendered and played.
- The learner can record responses or self-assessment.
- Outstanding morphological and semantic coverage is visible.
- Automated tests cover essential domain invariants and known failure modes.
- Documentation explains limitations and reproduction procedures.

Do not require autonomous lexical exercise generation for every selected word as an acceptance criterion for this initial implementation.

Do not claim that this broader objective has been achieved unless independently supported by evidence.

## 22. Regression tests

Use the existing positive, negative and disputed research examples as regression fixtures.

Include tests for:

- Strict one-word substitution.
- Exact target-form preservation.
- Source provenance.
- Invalid lexical substitution.
- Constant answer across a supposedly meaningful contrast.
- Incompatible grammatical agreement.
- Lexical repetition.
- Fixed fact-order shortcuts.
- Visual side-channel leakage.
- Missing factorial variants.
- Incorrect modality assumptions.
- Morphological-only success misclassified as lexical comprehension.
- Correct interpretation incorrectly classified as guessing.
- Individual exercise vulnerability mitigated by a targeted distractor group.
- Unresolved group-level vulnerability.
- Incorrect claims of independent validation.

Where previous evidence is disputed, preserve the disputed status rather than converting the fixture into unjustified ground truth.

## 23. Implementation process

Begin by reviewing the existing repository and proposing a minimal implementation plan.

Proceed with implementation of the vertical slice unless a consequential unresolved product decision prevents meaningful progress.

Prefer small, testable increments.

Ask the product owner only about decisions that cannot reasonably be made provisionally or that would materially alter pedagogical requirements, costs or architecture.

Do not stop implementation merely because some linguistic questions remain open.

Record unresolved research questions and ensure that the application can accommodate subsequent refinements.

## 24. Deliverables

Produce:

1. Working experimental application.
2. Strongly typed domain model.
3. Source retrieval and import interfaces.
4. Agent-assisted construction interface.
5. Exercise-group authoring and validation workflow.
6. Initial guessing-strategy probes.
7. Targeted distractor support.
8. Coverage tracking.
9. Audio and optional picture playback.
10. Automated regression tests.
11. Updated construction-strategy catalogue.
12. Updated failure-mode catalogue.
13. Architecture documentation and ADRs.
14. Example playable learning decks.
15. User instructions.
16. Developer instructions.
17. A milestone report identifying demonstrated functionality, limitations and evidence gaps.

Include instructions for how the product owner can enter a new Slovak word and use the application with the assistance of an intelligent agent.

The milestone report must distinguish the functionality actually implemented from future aspirations.

## 25. Long-term direction

The long-term objective remains an application capable of accepting arbitrary Slovak vocabulary and intelligently generating comprehensive, authentic, pedagogically valid exercises across applicable senses and inflected forms.

Do not abandon that objective because the first implementation requires intelligent authoring assistance or human review.

Use the experimental application as the common platform through which successful construction strategies, source-selection methods, targeted distractor generation, validation procedures and learning assessments can progressively mature.

Build the application in order to advance the research, rather than treating completion of the research as a prerequisite for building the application.
