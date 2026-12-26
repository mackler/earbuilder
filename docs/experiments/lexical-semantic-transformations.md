# Investigation of generalizable lexical-semantic exercise generation

## 1. Objective

Investigate whether the Slovak Vocabulary Builder can systematically generate contrastive exercises for previously unseen Slovak words that require understanding their lexical meaning, rather than merely recognizing their grammatical properties.

Build upon the successful unseen-lemma experiment, which demonstrated that a single generalized grammatical transformation could generate exercises for eight previously untargeted verbs.

The central research question is whether similarly reusable transformations can be developed for lexical semantics and subsequently composed with grammatical transformations.

This is a linguistic and computational investigation, not a mandate to expand production infrastructure.

## 2. Project orientation

Read:

- All applicable `AGENTS.md` files.
- Project requirements and acceptance criteria.
- Exercise theory.
- Open product questions and decision records.
- The technical feasibility study.
- The walking-skeleton results.
- The unseen-lemma experimental results.
- Existing experimental implementations and evaluation corpora.

Distinguish verified results from assumptions and provisional recommendations.

Preserve existing project requirements unless changes are explicitly approved by the product owner.

## 3. Fundamental distinction between competencies

Distinguish three categories of exercise families:

### A. Morphological contrast

Different inflected forms of the same lemma are contrasted.

The learner must interpret grammatical information such as person, number, gender, case, tense or mood.

### B. Lexical-semantic contrast

Different lemmas with compatible grammatical properties are contrasted.

The learner must understand the lexical distinction between them to determine the correct answer.

### C. Combined lexical and morphological contrast

Both lexical identity and grammatical properties are varied independently.

The learner must comprehend both dimensions to provide a complete and correct answer.

Do not classify an exercise as demonstrating lexical comprehension merely because the target word is required to recover grammatical information.

A grammatical solver that answers correctly without knowing the target's lexical meaning constitutes evidence that the exercise does not independently establish lexical comprehension.

## 4. Research reusable lexical-semantic transformations

Investigate linguistic relationships that could support generalized contrastive exercise generation, including:

- Antonymy.
- Converseness.
- Category membership.
- Co-hyponymy.
- Spatial relationships.
- Temporal relationships.
- Quantification.
- Frequency.
- Degree.
- Modality.
- Duration.
- Completion and aspect.
- Direction of action.
- Transfer of possession.
- Changes of state.
- Causation.
- Manner.
- Semantic roles.
- Entailment and presupposition.

Treat this list as an initial hypothesis, not an exhaustive classification.

Consult established work in lexical semantics, computational linguistics, lexical substitution, question generation, natural-language inference, contrastive learning and language assessment.

For each candidate relationship, investigate:

1. Whether the relationship can be represented systematically.
2. How suitable contrast words can be discovered automatically.
3. Whether the contrast supports literal single-word substitution.
4. What information distinguishes the alternatives.
5. Whether reusable question-generation patterns can be derived.
6. Whether the relationship applies across multiple previously unseen lemmas.
7. Whether reliable automated validation is possible.
8. What classes of words or senses it cannot handle.

Distinguish semantic relationships between dictionary headwords from relationships between particular lexical senses in particular sentence contexts.

Do not assume that dictionary synonyms, antonyms or semantic associates are automatically valid substitutions.

Investigate whether existing lexical databases, dictionaries, thesauri or semantic resources can supply these relationships.

## 5. Investigate a general-purpose transformation framework

Explore representing an exercise-generation transformation in terms of:

- Applicability conditions.
- Target part of speech.
- Source lexical sense.
- Required grammatical features.
- Candidate semantic alternatives.
- Syntactic requirements.
- Grammatical compatibility.
- Information changed by the substitution.
- Information preserved by the substitution.
- Question-generation strategy.
- Expected answer-generation strategy.
- Target-specific validation requirements.

A transformation should describe a reusable class of linguistic operations rather than contain rules for individual words.

Investigate deterministic, data-driven, AI-assisted and hybrid approaches.

Compare whether structured linguistic rules, lexical-resource retrieval, language-model reasoning or combinations of these methods can discover and instantiate transformations.

Avoid encoding handwritten substitution tables for the experimental target lemmas.

## 6. Investigate lexical-semantic necessity

Develop experimental tests for determining whether comprehension of the target word's meaning is necessary to answer a question correctly.

In particular, investigate adversaries that have access to:

- Grammatical analysis but not lexical meaning.
- Word forms and shared lexical roots.
- Non-target words in the statement and question.
- Word frequency and co-occurrence statistics.
- Explicit negation and other superficial cues.
- Previous exercise-family patterns.
- General background knowledge.

Attempt to determine whether such adversaries can recover the intended answer without interpreting the target's lexical meaning.

Compare:

1. The original exercise.
2. The exercise with the target occurrence masked.
3. The exercise with only morphological information about the target supplied.
4. The exercise with a semantically different but grammatically compatible substitute.
5. The exercise with alternative plausible target words.
6. The exercise with other potentially redundant information removed or varied.

Do not interpret failure by one particular solver as proof that the target is semantically necessary.

Use multiple independent forms of evidence and preserve uncertainty.

## 7. Investigate multidimensional contrastive families

Investigate whether lexical-semantic and morphological transformations can be composed.

For example:

| Statement | Source of bicycle | Return required |
| --- | --- | --- |
| Zajtra Petrovi požičiam bicykel. | Speaker | Yes |
| Zajtra Petrovi požičiaš bicykel. | Listener | Yes |
| Zajtra Petrovi darujem bicykel. | Speaker | No |
| Zajtra Petrovi daruješ bicykel. | Listener | No |

A possible common question is:

Od koho Peter dostane bicykel a bude ho musieť vrátiť?

This illustrates independent variation of lexical meaning and grammatical person. It is a synthetic, unvalidated example, not an approved published exercise.

Investigate whether analogous families can be generated automatically.

Evaluate whether:

- Each transformation can be applied independently.
- Transformations remain valid when composed.
- Each alternative changes the intended information.
- Other sentence content remains unchanged where required.
- Each question tests the intended competency.
- Distractors cannot be identified through grammatical form, ordering or provenance.
- The learner can answer only part of the question without understanding both dimensions.

Consider whether a complete answer can be assessed as a structure of multiple semantic components rather than a single correct/incorrect value.

Do not assume that all lexical and grammatical transformations commute or that every combination produces grammatical, natural or semantically coherent Slovak.

## 8. Experimental design

Use previously unseen target words selected independently of the development of the transformation rules.

Include a varied selection across parts of speech and semantic categories, rather than testing only verbs.

Where practicable, include:

- Verbs describing actions and states.
- Concrete and abstract nouns.
- Adjectives.
- Adverbs.
- Prepositions.
- Pronouns and quantifiers.
- Modal and aspectual distinctions.
- Polysemous words.
- Words with irregular or ambiguous morphology.

Establish the eligibility criteria, source partitions, random seed, selection budgets and stopping conditions before examining the held-out material.

Preserve rejected and unsupported targets in the evaluation denominator.

Do not quietly exclude difficult words after examining their results.

Investigate why the previous experiment found zero eligible roots in the UD test partition and 265 in the training partition. Determine whether corpus composition, annotation conventions or selection criteria explain the discrepancy.

Avoid claiming generalization from a selectively chosen corpus subset.

## 9. Autonomous generation experiment

For each selected target, attempt to perform the following operations automatically:

1. Identify the relevant lexical senses and grammatical forms.
2. Retrieve authentic source sentences from permitted linguistic resources.
3. Identify applicable semantic transformations.
4. Discover suitable contrasting words.
5. Evaluate grammatical compatibility.
6. Generate contrastive exercise families.
7. Generate target-free distractors.
8. Construct questions whose answers depend on the intended information.
9. Generate model answers and identify acceptable alternatives.
10. Apply deterministic and adversarial validation.
11. Record accepted, rejected, inconclusive and unsupported candidates.

Investigate both source-first and contrast-first generation where appropriate.

Include a language-model-assisted strategy if authorized and available. Compare it with structured and deterministic approaches.

Do not simulate successful semantic inference using handwritten responses and then count this as demonstrated autonomous generation.

Any experimental use of handwritten examples must be separately identified.

## 10. Independent validation

Maintain separation between exercise generation and evaluation.

Where linguistic judgment is required, prepare blind review materials for an independent Slovak reviewer.

Present the statement and question before revealing:

- The proposed answer.
- The target word.
- The generation strategy.
- The automated validation verdict.
- Whether the sentence is original or mutated.

Ask reviewers to assess:

- Naturalness.
- Grammatical correctness.
- Answerability.
- Lexical-semantic necessity.
- Morphological necessity, where claimed.
- Redundant information.
- Alternative interpretations.
- Shortcut opportunities.
- Counterfactual sensitivity.
- Suitability for conversational listening exercises.

Distinguish independently accepted exercises from mechanically verified exercises and unreviewed candidates.

Do not treat agreement between AI models as independent human validation.

Do not claim that exercise validity establishes actual learner mastery. That requires a separate learning evaluation.

## 11. Evaluation metrics

Report separate results for morphological, lexical and combined exercise families.

At a minimum, collect:

- Number of independently selected target lemmas.
- Number of applicable lexical senses.
- Number of retrieved authentic sentences.
- Number of applicable transformation classes.
- Number of automatically discovered contrasts.
- Number of attempted substitutions.
- Number of grammatically compatible substitutions.
- Number of semantic answer-changing substitutions.
- Number of generated exercise families.
- Number of target-free distractors.
- Number of candidates passing deterministic checks.
- Number of candidates passing semantic evaluation.
- Number of independently accepted and rejected families.
- Number of inconclusive and unsupported targets.
- Number of defects identified by each adversarial strategy.
- Development effort required to implement each transformation.
- Human review effort.
- Computational and external service costs.

Measure whether each reusable transformation generalizes across previously unseen lemmas without word-specific developer intervention.

Report acceptance rates, false acceptances, false rejections, abstentions and coverage gaps with their actual denominators.

Where metrics cannot be measured, explicitly report them as undefined or unmeasured.

## 12. Research questions to resolve

The final investigation should address:

1. Can reusable lexical-semantic transformations be discovered and represented systematically?
2. Which semantic relationship classes support useful exercise families?
3. Which classes require AI reasoning, and which can be handled deterministically?
4. Can transformations generalize to previously unseen words and senses?
5. Can source sentences be acquired systematically for those transformations?
6. How frequently does literal single-word substitution remain feasible?
7. Can lexical-semantic understanding be distinguished reliably from grammatical recognition?
8. Can lexical and grammatical transformations be composed?
9. Can adequate target-free distractors be generated automatically?
10. Can defective exercises be rejected automatically with acceptable reliability?
11. What proportion of the intended vocabulary-learning problem remains unsupported?
12. Does this approach justify a generalized transformation engine as part of the application architecture?

## 13. Engineering constraints

Reuse the existing Haskell experimental implementation and linguistic adapters where practicable.

Prefer strongly typed domain representations, pure transformations, explicit applicability conditions and testable invariants.

Use external linguistic tools and AI models where they supply capabilities not reasonably achievable by deterministic code.

Do not expand the production architecture, optimize unrelated infrastructure or undertake broad refactoring.

Do not incur external costs, upload restricted linguistic material or bypass source licensing conditions without approval.

Preserve existing experimental results and add regression tests for newly discovered failure modes.

## 14. Deliverables

Produce:

1. A review of relevant linguistic research and existing computational methods.
2. A proposed classification of reusable lexical-semantic transformations.
3. An experimental representation of transformation applicability conditions.
4. Reproducible experiments involving previously unseen target words.
5. Generated lexical and combined contrastive exercise families.
6. Target-free distractors.
7. Adversarial validation mechanisms and regression fixtures.
8. Blind independent-review materials.
9. Comparative evaluation results.
10. A report documenting unsupported cases, limitations and recommendations.
11. Proposed updates to the exercise theory and acceptance criteria.
12. Proposed architectural decision records if justified by the evidence.

Clearly distinguish established findings, research hypotheses, proposed requirements and architectural recommendations.

## 15. Execution and stopping conditions

Begin with a read-only review of the repository, previous experiments and relevant research.

Present a bounded investigation plan, proposed experimental scope, evaluation methodology, required resources, anticipated costs and unresolved product questions.

Do not undertake unrestricted implementation.

After approval, conduct the investigation in reproducible stages.

Prioritize demonstrating or disproving generalizable lexical-semantic exercise generation over improvements to peripheral software functionality.

Conclude by recommending one or more next steps based on the observed results.

A finding that the proposed approach cannot reliably generate suitable exercises is an acceptable research outcome.

Stop after delivering the experimental evidence and recommendations. Await product-owner approval before further production development.
