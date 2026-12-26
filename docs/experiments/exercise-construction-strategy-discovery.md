
# Investigation: Exercise-construction strategy discovery, generalization and failure-mode analysis

## 1. Objective

Establish a systematic, evidence-based foundation for constructing pedagogically valid Slovak vocabulary exercises.

The project has produced several promising individual exercises, but has not yet demonstrated that the strategies underlying these exercises can be generalized reliably across different words, senses, inflected forms and published sentences.

The purpose of this investigation is to bridge that gap.

Produce and maintain two durable research artifacts:

- `docs/research/exercise-construction-strategy-catalogue.md`
- `docs/research/exercise-failure-mode-catalogue.md`

These documents are intended to become authoritative project resources consulted by future investigators, exercise generators, validators and software developers.

They must describe reusable knowledge, supported by experimental evidence, rather than merely summarize the activities of this investigation.

## 2. Product-owner decisions

The product owner has established the following principles:

1. Lexical comprehension is the primary objective of the application.
2. Exercises that test lexical comprehension are strongly preferred.
3. Exercises that test only morphological or grammatical comprehension are permitted exceptions.
4. Exercises that simultaneously test lexical and grammatical comprehension are desirable.
5. A strategy need not apply to every Slovak word or every grammatical construction.
6. The eventual application may employ a portfolio of specialized strategies.
7. No individual correct answer need demonstrate complete mastery of a word. Consistent performance across diverse and independently varied exercises provides stronger evidence of comprehension.
8. Listening comprehension has priority over spoken production.
9. Exhaustive coverage of applicable inflected forms remains a product objective.
10. Published linguistic material should be preserved as faithfully as practicable.

Do not interpret permission to generate purely morphological exercises as permission to substitute them routinely for more difficult lexical-comprehension exercises.

For every purely morphological exercise, record why a satisfactory lexical or joint-comprehension exercise was not constructed and whether the morphological exercise fills a genuine pedagogical need.

Report lexical, joint and purely morphological results separately.

## 3. Review existing project evidence

Read the applicable project requirements, architectural decisions, experimental protocols, reports, candidate exercises, validation records and previously rejected examples.

Pay particular attention to:

- The feasibility study.
- Walking-skeleton experiments.
- Unseen-lemma experiments.
- Deterministic lexical-semantic experiments.
- LLM and hybrid comparisons.
- Contrastive semantic selection experiments.
- Visual and multimodal experiments.
- Linguistic source acquisition experiments.
- Dictionary-guided retrieval experiments.
- Expert-assisted construction from original Slovak dramatic sources.

Recover useful insights from unsuccessful experiments as well as successful ones.

Do not assume that a previous model-approved exercise is genuinely valid. Reassess the evidence supporting its approval.

Where earlier conclusions conflict with subsequent evaluations, preserve and explain the discrepancy.

## 4. Distinguish linguistic competencies

Establish a typed conceptual taxonomy of the competencies that exercises may test.

Include at least:

- Lexical meaning.
- Sense discrimination.
- Idiomatic meaning.
- Recognition of inflected forms.
- Grammatical person.
- Grammatical number.
- Grammatical gender.
- Grammatical case.
- Tense.
- Mood.
- Aspect.
- Voice.
- Polarity.
- Modality.
- Grammatical government.
- Quantification.
- Temporal interpretation.
- Pragmatic meaning.
- Spoken lexical retrieval.
- Joint lexical and grammatical comprehension.

For each competence, explain:

- What the learner must understand.
- What observable response provides evidence of understanding.
- What alternative competencies might enable the same response.
- Whether the competence is lexical, morphological, grammatical, pragmatic or joint.
- What kinds of variation are needed to distinguish successful comprehension from memorization or guessing.

Do not equate recognition of a grammatical feature with knowledge of a word's lexical meaning.

Do not equate production of a correct answer with successful retrieval of the intended target word when alternative wording is possible.

## 5. Establish a catalogue of semantic relationships

Investigate semantic relationships that can support exercise construction.

Include, without being limited to:

- Contrasting actions.
- Opposite directions.
- Spatial relationships.
- Temporal relationships.
- Causality.
- Possession.
- Acquisition and relinquishment.
- Transfer.
- Permission and obligation.
- Possibility and impossibility.
- Inclusion and exclusion.
- Presence and absence.
- Change of state.
- Physical properties.
- Quantity.
- Comparison.
- Emotional states.
- Social interactions.
- Decisions and responses.
- Participant roles.
- Intentions.
- Contrasting semantic categories.

For each relationship, investigate:

- Applicable parts of speech.
- Representative Slovak lexical examples.
- Relevant sense distinctions.
- Potential contrasting words or constructions.
- Grammatical compatibility requirements.
- Whether the relationship can be established through spoken language.
- Whether it can be established visually.
- Whether it requires complementary spoken and visual context.
- Whether it supports strict one-word substitution.
- Whether it gives rise to identifiable failure modes.

Do not assume that contrasting words must be dictionary antonyms.

Do not assume that an antonym relationship between lemmas establishes contextual compatibility between particular inflected occurrences.

## 6. Discover exercise-construction strategies

Investigate reusable construction patterns underlying the project's existing examples and newly constructed exercises.

Candidate strategies include:

### Semantic selection

The context establishes multiple distinguishable facts. Understanding the target word allows the learner to select the relevant fact and answer the question.

### Semantic interpretation

The target-bearing utterance establishes a fact, relationship or event whose meaning or consequence must be understood to answer a question.

### Visual semantic selection

A visual scene establishes facts without expressing them lexically. The learner must understand the spoken target word to select the relevant visual information.

### Complementary audiovisual interpretation

Spoken and visual information jointly establish the context necessary to answer the question.

### Contextual sense discrimination

The learner must interpret a word's intended meaning in a particular context.

### Contextual lexical contrast

A meaningful substitution within an authentic sentence changes the described situation and consequently changes the correct answer.

### Morphological selection

The grammatical properties of the target word-form determine the relevant participant, entity, time or relationship.

Treat purely morphological implementations of this strategy as exceptions unless combined with lexical comprehension.

### Lexical production

The learner understands the statement and question and retrieves appropriate vocabulary when formulating the answer.

Distinguish successful communication from production of the particular target word.

### Dictionary-guided construction

Lexicographical evidence, including phrases and collocations, guides retrieval of suitable published sentences and selection of semantic contrasts.

Determine whether this is best represented as an exercise-construction strategy, a source-selection strategy or a reusable supporting mechanism.

The list is not exhaustive.

Discover additional strategies where justified by actual examples.

Distinguish genuinely different strategies from superficial variations of the same underlying mechanism.

## 7. Formalize each strategy

For every candidate strategy, create a catalogue entry with the following fields.

### Identification

- Stable strategy identifier.
- Descriptive name.
- Definition.
- Research status.

### Pedagogical objective

- Intended linguistic competence.
- Whether the strategy tests lexical comprehension.
- Whether it tests grammatical comprehension.
- Whether it requires listening, speaking or both.
- The specific evidence of comprehension that a correct response is intended to provide.

### Applicability

- Applicable parts of speech.
- Applicable semantic relationships.
- Applicable grammatical constructions.
- Required characteristics of the target word-form.
- Required characteristics of the source sentence.
- Required availability of contextual information.
- Suitable presentation modalities.
- Known restrictions.
- Conditions under which the strategy must abstain.

### Inputs

Specify the information required by the strategy, distinguishing:

- Required inputs.
- Optional inputs.
- Published linguistic evidence.
- Automatically derived linguistic annotations.
- Semantic hypotheses.
- Contextual facts.
- Visual information.

### Construction procedure

Describe the procedure sufficiently precisely that another investigator could attempt to apply it.

Include:

- Source-sentence selection.
- Target-sense selection.
- Selection of a contrasting word.
- Construction or selection of contextual information.
- Construction of the statement, question and answer.
- Derivation of questions from published declaratives where appropriate.
- Generation of strict lexical variants.
- Generation of unrelated distractors.
- Permitted variations.
- Source preservation.

Identify decisions that require creativity or semantic judgment rather than pretending that every step is deterministic.

### Invariants

State the properties that must remain true across valid applications.

Include where appropriate:

- Exact target word-form.
- Relevant source wording.
- Grammatical construction.
- Semantic relationship.
- Necessity of understanding the target.
- Correctness and uniqueness of answers.
- Validity of alternative lexical substitutions.
- Absence of target leakage.
- Appropriate contextual grounding.

### Validation

Describe:

- Mechanical validation.
- Linguistic validation.
- Semantic validation.
- Counterfactual validation.
- Adversarial validation.
- Visual validation where applicable.
- Human-review requirements.
- Known limitations of automatic validators.

### Evidence

Include:

- Successful examples.
- Rejected examples.
- Borderline examples.
- Source provenance.
- Experimental references.
- Independent evaluation results.
- Known counterexamples.
- Unresolved questions.

### Automation potential

Distinguish:

- Deterministic procedures.
- Operations supported by linguistic resources.
- Heuristic decisions.
- LLM-assisted semantic reasoning.
- Decisions requiring human judgment.

Identify candidate typed inputs, outputs and constraints suitable for a future Haskell implementation, without requiring implementation of a production engine.

## 8. Preserve authentic published language

All strategies must respect the existing source requirements.

At least one target-bearing sentence in an exercise must be based on a published Slovak source.

Prefer examples from authoritative Slovak dictionaries.

Generating a question from a published declarative sentence is explicitly allowed and encouraged when it preserves the exact target word-form and preferably changes few other words.

Preserve the original lexical construction, arguments, dependent clauses and natural complexity wherever practicable.

Do not confuse preservation of the exact target spelling with preservation of its original published construction.

Do not confuse permitted interrogative derivation with the subsequent strict lexical substitution used to construct contrastive variants.

Retain the product owner's priority sources:

- The JÚĽŠ SAV dictionary portal.
- The Slovak National Corpus.
- Krížom-krážom.
- Lingea dictionaries.
- slovake.eu.
- Original Slovak radio dramas, plays and cinema and television screenplays.

Use dictionary-guided retrieval where appropriate.

Preserve previously established exclusions concerning closed captions, translated subtitles, foreign-production dubbing scripts and television interview transcripts.

Continue to treat the project as exclusively for the product owner's personal use.

## 9. Discover and formalize exercise failure modes

Develop a systematic catalogue of ways in which superficially convincing exercises can fail to test the intended competence.

Investigate at least:

### Lexical leakage

- Repetition of the target word.
- Repetition of another inflected form.
- Shared lexical roots.
- Transparent echoes of the question.
- Repetition of distinctive contextual words that identify the answer without target comprehension.

### Structural shortcuts

- Correct-answer position bias.
- Order of contextual facts.
- Agreement cues that disclose the answer independently of lexical meaning.
- Systematic differences between original and substituted sentences.
- Predictable exercise templates.

### Semantic defects

- Multiple valid answers.
- Incorrect answer keys.
- Insufficiently established facts.
- Merely plausible answers.
- Unsupported negative conclusions.
- Confusion between contradiction and absence of evidence.
- Semantic overlap between allegedly contrasting words.
- Failure of substitution to change the answer.
- Incorrect sense identification.
- Lexical substitution incompatible with contextual meaning.
- Reliance on background knowledge instead of target comprehension.

### Linguistic defects

- Incorrect inflection.
- Grammatical disagreement.
- Incompatible government.
- Unnatural collocations.
- Implausible argument structures.
- Unidiomatic wording.
- Contrived complexity.
- Inappropriate register.

### Source defects

- Loss of the original construction.
- Excessive rewriting.
- Incorrect published-source attribution.
- Unrecognized fragments.
- Missing narrative context.
- Treating an automatically generated annotation as established truth.

### Visual and multimodal defects

- Visual ambiguity.
- Visual salience.
- Positional bias.
- Irrelevant visual characteristics that predict the answer.
- Unclear motion or chronology.
- Assuming unobservable mental states.
- Text leakage.
- Cross-modal redundancy.
- Memorization of fixed image–answer associations.

### Pedagogical defects

- Testing morphology while claiming to test lexical comprehension.
- Testing general reasoning without testing the target word.
- Requiring unnecessarily difficult surrounding vocabulary.
- Excessive working-memory demand.
- Questions requiring unnatural metalinguistic analysis.
- Repetition that encourages memorization rather than generalization.
- Accepting a single success as proof of mastery.
- Confusing correct communication with retrieval of the intended lexical item.

### Evaluation defects

- Evaluator access to answer keys before answering.
- Generator and final evaluator sharing inappropriate contextual information.
- Rubrics that penalize intended modality-specific behaviour.
- Post-hoc acceptance changes.
- Unreported failures.
- Treating correlated variants as independent observations.
- Counting automatic approval as human validation.
- Confusing technical playback success with pedagogical validity.

Discover additional failure modes from the actual experimental material.

## 10. Formalize each failure mode

Each catalogue entry should include:

- Stable failure-mode identifier.
- Descriptive name.
- Definition.
- Explanation of why it threatens the intended pedagogical objective.
- Applicable exercise types.
- A minimal illustrative example.
- An example from actual project evidence where available.
- Observable warning signs.
- A procedure for reproducing or exposing the failure.
- Possible automatic detection methods.
- Limitations of those detection methods.
- Adversarial tests.
- Potential corrective actions.
- Conditions requiring rejection.
- Related strategy identifiers.
- References to supporting experimental evidence.

Distinguish:

- Definitive invalidity.
- Strong evidence of a defect.
- Potential vulnerability.
- Unresolved uncertainty.

Not every warning sign establishes that an exercise is invalid. Avoid transforming heuristic detectors into unjustified absolute rules.

## 11. Cross-reference strategies and failure modes

The two catalogues must be complementary.

Every strategy must identify the failure modes to which it is particularly susceptible.

Every failure mode must identify the strategies and exercise configurations it threatens.

Create a strategy–failure-mode compatibility matrix showing:

- Applicable validation tests.
- Known vulnerabilities.
- Known mitigations.
- Unresolved validation problems.

Use stable identifiers for cross-references rather than relying solely on document headings or prose descriptions.

The strategy catalogue should become a guide to construction.

The failure-mode catalogue should become a guide to adversarial validation.

## 12. Develop counterfactual and independently varied tests

Investigate validation through controlled variation of exercise components.

Where applicable, independently vary:

- The target lexical item.
- The grammatical form.
- The entities associated with contextual facts.
- The order of spoken contextual facts.
- The position of the correct answer.
- The surrounding vocabulary.
- The presentation modality.
- Visual object positions.
- Visual colours.
- Irrelevant visual properties.
- The published source sentence.

For semantic-selection exercises, investigate crossed designs in which:

1. Two lexical alternatives select different facts.
2. Contextual associations are independently exchanged.
3. Both lexical alternatives follow the changed associations.
4. Fact order is varied independently of those associations.

The objective is to prevent a correct answer from being predicted by a systematic correlation unrelated to the intended semantic distinction.

Investigate analogous counterfactual designs for other strategies.

Use target masking, question-only tests, statement-only tests, picture-only tests and grammatical-only tests where appropriate.

Do not apply these tests indiscriminately.

For example, a picture-led exercise is intended to be answerable using the picture and the spoken question. That is not a defect.

Recognize that a learner can occasionally guess correctly. Evaluate whether exercise families provide evidence of comprehension beyond systematic shortcuts and chance success.

Do not assign an arbitrary chance probability to open spoken responses.

## 13. Establish strategy maturity levels

Assign each strategy one of the following research statuses.

### Level 0 — Hypothesized

The strategy has been proposed but no convincing example has been independently evaluated.

### Level 1 — Exemplified

At least one promising exercise has been constructed and independently evaluated.

### Level 2 — Characterized

The strategy's prerequisites, procedure, invariants, applicability and known failure modes have been documented and examined.

### Level 3 — Generalized

The strategy has demonstrated repeatable success across independently selected target words, senses or grammatical forms and previously unused published source sentences.

### Level 4 — Operationally validated

An implemented generator or authoring workflow can recognize suitable opportunities, apply the strategy, identify unsuitable candidates and demonstrate reliable performance under a predefined independent evaluation protocol.

Record separately whether the supporting evidence is:

- Investigator judgment.
- Independent model evaluation.
- Human linguistic review.
- Actual learner testing.

Do not require a fully deterministic algorithm for Level 4. An intelligent human-assisted or LLM-assisted workflow may qualify if its operating conditions and measured reliability are established.

Do not promote strategies merely because multiple variants of one example pass automated checks.

## 14. Select a narrow initial experimental programme

Rather than attempt to validate every proposed strategy immediately, concentrate on a small number with the strongest existing evidence.

Give initial priority to:

1. Semantic selection between contrasting actions or facts.
2. Visual lexical-semantic selection.
3. Semantic interpretation of an authentic target-bearing statement.

These three directly support the product owner's primary interest in lexical comprehension.

Morphological selection may be studied as a supplementary diagnostic strategy or as part of joint lexical and grammatical exercises.

The investigator may propose a different ordering if existing evidence justifies it, but must explain the decision.

For each selected strategy:

- Recover representative existing examples.
- Characterize their underlying construction.
- Identify relevant failure modes.
- Construct new examples.
- Test independently varied versions.
- Investigate generalization across different words and sources.
- Record unsuccessful attempts and reasons for abstention.

Do not allocate effort primarily to the easiest purely morphological constructions at the expense of lexical comprehension.

## 15. Test genuine generalization

For each selected strategy, establish a development collection and a separate evaluation collection.

Use development examples to characterize the strategy and discover appropriate mitigations.

Before inspecting final evaluation outcomes, freeze:

- The strategy description.
- Applicability criteria.
- Validation rubric.
- Target selection procedure.
- Generation budget.
- Acceptance criteria.

Select independently sampled evaluation targets and previously unused published sentences.

Include difficult but applicable cases and deliberately selected out-of-scope cases to test whether the strategy correctly abstains.

Where practical, test each strategy across at least five different applicable lemmas rather than repeatedly modifying one successful example.

Include multiple inflected forms and senses where relevant.

Avoid counting multiple variants derived from one source sentence as independent successful generalizations.

Do not silently exclude applicable targets that prove difficult.

Distinguish:

- Strategy inapplicability.
- Failure to obtain a suitable published sentence.
- Failure to identify a suitable contrast.
- Failure to construct a valid exercise.
- Failure of independent validation.

If practical constraints prevent a meaningful held-out evaluation, report the limitation and retain the strategy at its current maturity level.

## 16. Independent evaluation

Use independent evaluators that have not participated in constructing the exercises or developing their acceptance rationales.

Where possible, require evaluators to:

1. Answer questions and record uncertainty before seeing answer keys.
2. Commit these initial responses to persistent records.
3. Examine the intended answers and contrasting variants.
4. Evaluate grammar, semantic validity and source fidelity.
5. Attempt to solve the exercises without understanding the target word.
6. Search explicitly for known and previously unidentified failure modes.
7. Record acceptance, rejection or uncertainty with reasons.

The final evaluator must not serve simultaneously as the generator's iterative repair mechanism.

If automated evaluations disagree, preserve the disagreements and investigate their causes.

Where independent human linguistic review is unavailable, prepare the materials for later review and clearly label all conclusions as provisional.

Do not claim that learner vocabulary acquisition has been demonstrated without appropriate learner testing.

## 17. Experimentally validate failure-mode detection

Do not limit the investigation to finding good exercises.

Deliberately construct or select defective examples exhibiting established failure modes.

Determine whether proposed validation procedures actually detect the defects.

Where practical, construct minimally different pairs consisting of:

- A provisionally valid exercise.
- A corresponding exercise containing one deliberately introduced defect.

Investigate whether removing or modifying the defect changes the validation result appropriately.

Measure:

- Detected defects.
- Missed defects.
- False alarms on apparently valid exercises.
- Inconclusive judgments.
- Evaluator disagreement.
- Cost and complexity of validation.

Do not assume that a detector capable of recognizing one example of a failure mode can detect all manifestations of that failure mode.

Record detector limitations in the failure-mode catalogue.

## 18. Measure pedagogically relevant outcomes

For every strategy studied, report:

- Number of independent target opportunities.
- Number of applicable targets.
- Number of source sentences examined.
- Number of candidate exercises.
- Number of abstentions.
- Number of lexical exercises.
- Number of joint lexical and grammatical exercises.
- Number of purely morphological exercises.
- Number of exercises passing mechanical validation.
- Number provisionally accepted by independent model evaluators.
- Number accepted by independent human reviewers, if any.
- Number of distinct lemmas and inflected forms successfully covered.
- Source-sentence retention.
- Observed failure modes.
- Results of counterfactual and adversarial testing.
- Effort and computational cost where measurable.

Report both yield conditional on strategy applicability and yield over the full requested population.

A strategy specializing in a narrow linguistic phenomenon may be valuable even if its overall population coverage is small.

Do not combine results from different competence categories in a way that conceals poor lexical-comprehension yield.

## 19. Make the catalogues suitable for future automation

The two Markdown documents must be understandable to human readers and usable by future intelligent coding agents.

Use:

- Stable identifiers.
- Consistent entry structures.
- Explicit prerequisites.
- Explicit invariants.
- Explicit applicability and abstention conditions.
- Cross-references.
- Experimental evidence.
- Positive and negative examples.
- Research-status labels.
- Clearly identified unresolved questions.

Use version-controlled structured fixtures alongside the catalogues where helpful.

Fixtures should make it possible to reproduce and regression-test representative valid exercises, known failure cases and counterfactual variants.

Investigate whether the information can subsequently be represented using typed Haskell data structures.

However, do not spend substantial effort implementing a production strategy engine during this investigation.

The immediate objective is durable, experimentally grounded knowledge.

## 20. Maintenance policy

Treat the catalogues as living research artifacts.

Future experiments should:

- Add newly discovered strategies.
- Refine existing applicability criteria.
- Add newly observed failure modes.
- Strengthen or qualify supporting evidence.
- Record contradictory results.
- Update maturity levels when justified.
- Preserve historically important counterexamples.
- Add regression fixtures for newly discovered defects.

Distinguish active recommendations from deprecated or disproven strategies.

Do not silently delete rejected hypotheses or contradictory experimental observations.

New experimental reports should reference and update the catalogues rather than create disconnected competing descriptions of the same strategies.

## 21. Deliverables

Produce the two principal durable artifacts:

1. `docs/research/exercise-construction-strategy-catalogue.md`
2. `docs/research/exercise-failure-mode-catalogue.md`

Also produce:

- An experimental report describing the investigation performed.
- Supporting source and provenance records.
- Representative positive and negative exercise fixtures.
- Independent validation records.
- Counterfactual test results.
- A strategy–failure-mode matrix.
- A small playable listening-review collection of the most promising lexical and joint-comprehension exercises, with associated pictures where appropriate.
- Recommendations for the next implementation milestone.

Ensure the catalogues themselves contain enough information to be useful to future agents without requiring them to reconstruct the entire history of project experiments.

## 22. Final research questions

The final report must explicitly answer:

1. Which genuinely distinct exercise-construction strategies have been identified?
2. What linguistic prerequisites make each strategy applicable?
3. Which strategies require lexical comprehension?
4. Which strategies test only grammatical or morphological comprehension?
5. Which strategies support joint comprehension?
6. Which strategies have demonstrated genuine generalization?
7. Which strategies remain hypothetical or insufficiently validated?
8. Which failure modes most frequently invalidate apparently promising exercises?
9. Which failure modes can be reliably detected automatically?
10. Which failure modes require semantic reasoning or human judgment?
11. Which corrective actions demonstrably improve exercise quality?
12. Which properties of published sentences predict their suitability for particular strategies?
13. Which decisions can be implemented deterministically?
14. Which decisions should be delegated to an intelligent generator?
15. Is there now sufficient evidence to begin implementing a strategy-based experimental vocabulary builder?

Do not claim that a reliable general-purpose exercise generator has been achieved merely because the investigation produces extensive documentation.

The success of this investigation is measured by the quality, usefulness, empirical grounding and durability of the knowledge captured in the two catalogues.
