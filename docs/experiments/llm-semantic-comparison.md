# Comparative investigation of deterministic, LLM-based and hybrid exercise generation

## 1. Objective

Conduct a controlled comparative experiment to determine whether language-model reasoning improves the automatic generation of pedagogically valid Slovak vocabulary exercises compared with the deterministic lexical-semantic transformations investigated previously.

The primary objective is listening comprehension. Exercises containing the target word in the statement or question have priority over exercises requiring production of the target word in the answer.

Investigate whether an intelligent generator can select, adapt and combine general exercise-construction strategies across previously unseen Slovak vocabulary without requiring handwritten rules for individual words.

This is an experimental investigation, not a production implementation mandate.

## 2. Project orientation

Read all applicable repository instructions, project requirements, exercise theory, acceptance criteria, open questions, decision records and prior experimental reports.

Pay particular attention to:

- The unseen-lemma experiment.
- The lexical-semantic transformation catalogue.
- The lexical-semantic experiment and its frozen protocol.
- The generated candidates and rejected attempts.
- The adversarial validation results.
- ADR-003.

Preserve existing requirements except where the product owner has explicitly clarified or revised them in this specification.

In particular, this specification clarifies that transforming a published declarative sentence into a question is permitted and encouraged under the conditions described below. Update any conflicting requirements or acceptance criteria accordingly, documenting the clarification.

## 3. Competencies and exercise priorities

Distinguish:

- Receptive lexical comprehension.
- Receptive morphological comprehension.
- Combined lexical and morphological comprehension.
- Active lexical retrieval.
- Target-free controls.

Prioritize the following two listening exercise types.

### Type S: Target word in the statement

The target conveys information about an entity, event, relationship or situation.

A contrasting statement changes the information supplied, ideally while the question remains identical.

The correct answer must change because of the semantic or grammatical difference introduced by the substitution.

### Type Q: Target word in the question

The target determines which information the learner is being asked to retrieve.

The statement supplies sufficient information to answer multiple alternative questions.

A contrasting question changes the information requested, ideally while the statement remains identical.

The correct answer must change accordingly.

Type Q exercises are of comparable priority to Type S exercises. Do not treat them as a secondary or optional form of listening practice.

Investigate joint-placement exercises separately, identifying repetition or priming effects.

Answer-only exercises may be included as a lower-priority exploratory category but must not displace the principal listening investigations.

## 4. Authentic sentence preservation and interrogative transformation

The purpose of using published Slovak sentences is to train the learner's ear to understand authentic Slovak vocabulary embedded in natural sentence constructions.

The pedagogical benefit derives substantially from preserving the linguistic context in which the target word occurs.

A published target-bearing sentence may therefore be used in several ways:

### A. Verbatim use

Use the published sentence unchanged as a statement, question or answer, as appropriate.

### B. Interrogative transformation

Transform a published declarative sentence into an interrogative sentence containing the target word.

This is explicitly permitted and encouraged.

The transformation must:

- Preserve the target word's exact inflected form.
- Preserve its intended lexical sense and grammatical interpretation.
- Preserve as much of the surrounding published wording as practicable.
- Preserve relevant syntactic and semantic relationships.
- Produce a grammatical, natural and meaningful Slovak question.

Prefer transformations requiring few changes to the original sentence.

Changes to punctuation, capitalization, word order, interrogative elements and other words are permitted where necessary to construct a natural question. However, avoid rewriting substantial portions of the published sentence merely to simplify exercise generation.

The objective is not necessarily to minimize the edit count at the expense of natural Slovak. It is to maximize exposure to the original authentic linguistic construction while obtaining a useful question.

For example, using a synthetic illustration:

- Declarative sentence: Peter odmietol ponuku od Evy.
- Interrogative transformation: Kto odmietol ponuku od Evy?

The target form odmietol remains unchanged, and nearly the entire original sentence is preserved.

Investigate reusable interrogative transformations, including:

- Replacing a subject with an interrogative pronoun.
- Replacing an object with an appropriately inflected interrogative pronoun.
- Asking about a location.
- Asking about a time.
- Asking about a quantity.
- Asking about a participant.
- Asking about a reason or circumstance.
- Asking about another sentence constituent.
- Converting a statement into a natural polar question, where pedagogically appropriate.

Do not remove the target word when performing the interrogative transformation.

### C. Contrastive transformation

After establishing the target-bearing statement or question, generate a contrasting version by substituting another word for the target.

Preserve the remainder of the selected statement or question in accordance with the existing single-word substitution requirement.

For example:

- Source declarative: Peter odmietol ponuku od Evy.
- Derived question: Kto odmietol ponuku od Evy?
- Contrastive question: Kto prijal ponuku od Evy?

The interrogative transformation and contrastive transformation are distinct operations.

The requirement to preserve all non-target words during contrastive substitution applies to the already established statement or question. It does not prohibit the preceding interrogative transformation of the published source.

### D. Provenance and preservation measurements

Record separately:

- The original published sentence.
- The exact target occurrence.
- The interrogative transformation, if applicable.
- All changes made during the interrogative transformation.
- The resulting target-bearing sentence.
- The contrastive substitution.
- The resulting contrasting sentence.
- Source citation and applicable usage conditions.

Distinguish verbatim quotations from source-derived interrogatives and contrastive mutations.

A compliant interrogative transformation satisfies the authentic-source requirement. It must not be mislabeled as a verbatim quotation.

Measure the degree of source preservation using appropriate indicators, such as:

- Number of unchanged words.
- Number of inserted, removed or substituted words.
- Preservation of the order of retained words.
- Preservation of the target's immediate linguistic context.
- Preservation of relevant syntactic relationships.

Compare these measures against grammaticality, naturalness and pedagogical usefulness.

Do not impose an arbitrary numerical edit-distance acceptance threshold without product-owner approval.

Wholly synthetic sentences may be used for experimental controls but must not be counted as satisfying authentic-source requirements.

## 5. Exercise-construction strategies

Investigate a repertoire of general strategies, including:

- Entity identification.
- Category classification.
- Spatial relationships.
- Temporal ordering.
- Participant and semantic role identification.
- Selection among alternatives.
- Inference of consequences.
- Changes of state.
- Quantification and scope.
- Frequency.
- Modality.
- Comparison and degree.
- Manner.
- Completion and aspect.
- Lexical sense discrimination.
- Combinations of lexical and grammatical distinctions.

Treat these as possible reasoning strategies, not mandatory templates.

Allow the language model to propose additional strategies when justified by contextual meaning.

For each generated exercise family, identify:

1. The intended lexical sense and grammatical interpretation.
2. The selected exercise-construction strategy.
3. The semantic distinction being tested.
4. The information that changes under substitution.
5. The information preserved by substitution.
6. Why answering the question depends on the target.
7. Which alternative answers may be valid.
8. What contextual assumptions must hold.

Do not force the generator to use an inappropriate predefined strategy.

## 6. Generalized generation procedure

Investigate whether the following reasoning procedure generalizes across lexical categories:

1. Retrieve a suitable published sentence containing the target form.
2. Determine what information the target contributes in its published context.
3. Identify semantically distinct and grammatically compatible alternatives.
4. Identify a fact or information request that distinguishes the alternatives.
5. Decide whether to use the published sentence as a statement or transform it into a question.
6. Where doing so is appropriate, perform a minimally disruptive interrogative transformation.
7. Construct the remaining exercise sentences.
8. Generate contrasting variants and distractors.
9. Verify that each answer depends on the intended information.
10. Reject or revise candidates that fail validation.

For Type S, investigate what information changes in the situation being described.

For Type Q, investigate how the target changes which information the learner is being asked to retrieve.

When constructing the statement for a Type Q exercise, consider supplying multiple distinguishable facts so the learner must understand the question to decide which fact is requested.

For example:

- Statement: Eva ponúkla prácu Petrovi aj Martinovi, ale Peter ju nechcel prijať, zatiaľ čo Martin s ponukou súhlasil.
- Question: Kto odmietol ponuku od Evy?
- Answer: Peter.
- Contrasting question: Kto prijal ponuku od Evy?
- Contrasting answer: Martin.

This example is synthetic and illustrates the mechanism only. Its lexical cues and naturalness remain subject to validation.

Investigate both source-first and contrast-first generation.

Record unsuccessful retrievals, transformations and generation attempts rather than reporting only successful candidates.

## 7. Experimental arms

Compare three approaches.

### Arm A: Deterministic baseline

Use existing structured linguistic resources, predefined semantic transformations, grammatical compatibility checks and deterministic question-generation rules.

Reuse the implementations from earlier experiments.

Investigate generally applicable deterministic interrogative transformations so the baseline can construct Type Q exercises where feasible.

Permit only predeclared, generally applicable improvements. Do not introduce target-specific rules after inspecting held-out examples.

If a particular exercise type remains unsupported, report it explicitly rather than misrepresenting the comparison.

### Arm B: LLM-based semantic generation

Supply the language model with:

- Exercise requirements.
- The target lemma, sense and form where available.
- Permitted authentic source sentences.
- Relevant morphological information.
- General acceptance criteria.
- The repertoire of exercise-construction strategies.
- The source-preservation and interrogative-transformation requirements.

Allow the model to determine contextual meanings, discover semantic contrasts, select strategies, transform declarative sentences into questions and construct exercise families.

Do not supply manually selected substitutions, target-specific question templates or predetermined semantic answer categories.

Use an actual language model. Do not substitute handwritten outputs or simulated semantic inference.

### Arm C: Hybrid generation

Combine structured linguistic retrieval and analysis with LLM semantic reasoning.

Use deterministic tools to supply or constrain:

- Morphological paradigms.
- Possible lexical senses.
- Candidate semantic relationships.
- Grammatically compatible substitutions.
- Source sentence retrieval.
- Target occurrence identification.
- Interrogative transformation candidates, where appropriate.
- Source-preservation measurements.
- Literal contrastive substitutions.

Allow the language model to select, reject or supplement candidate contrasts, determine contextual applicability, perform necessary interrogative transformations and construct exercises.

Do not force the model to accept unsuitable alternatives merely because they were retrieved from a structured resource.

Apply equivalent final validation requirements to all experimental arms.

## 8. Experimental sample

Select a frozen, previously unseen sample of Slovak lemmas covering multiple parts of speech and semantic categories.

Use at least two separately reported populations:

- A broad primary sample selected independently of semantic-resource coverage.
- An enriched diagnostic sample containing words likely to support informative contrasts.

Do not replace primary-sample failures with more convenient words.

Where practical, reuse the earlier frozen sample as a supplementary regression benchmark, but do not describe previously inspected material as held-out.

Record:

- Sampling procedure and seed.
- Exclusion criteria.
- Source partitions.
- Selected lexical senses and grammatical forms.
- Search budgets.
- Generation budgets.
- Retry limits.
- Stopping conditions.

Freeze these choices before inspecting evaluation outputs.

Use comparable retrieval and generation budgets across arms.

Evaluate Type S and Type Q separately using comparable target populations.

## 9. Contrastive family construction

Require candidate families to demonstrate meaningful counterfactual variation.

For Type S:

- Change the target-bearing statement.
- Preserve the question where possible.
- Verify that the semantic answer changes.

For Type Q:

- Preserve the statement where possible.
- Change the target-bearing question.
- Verify that the semantic answer changes.

Include target-free distractors in both categories.

Evaluate lexical contrasts using grammatically compatible substitutions and grammatical contrasts with lexical meaning preserved.

Investigate crossed lexical and grammatical transformations as a secondary experiment.

Prefer questions with informative open-ended answers over binary questions where feasible.

Do not introduce unnecessary complexity solely to avoid yes/no questions.

## 10. Adversarial validation

Evaluate candidate exercises against reliable shortcut strategies.

Include at least:

- Lexical matching and shared-root matching.
- Morphology-only analysis.
- Target masking.
- Redundant contextual information.
- Answer invariance after substitution.
- Implausible or unnatural alternatives.
- Predictable affirmative and negative answers.
- World-knowledge shortcuts.
- Original-versus-mutated sentence identification.
- Unintended grammatical clues.
- Missing temporal or spatial reference points.
- Unresolved pronouns or participant roles.
- Alternative lexical interpretations.
- Incorrect assumptions about ownership, causality or event completion.

For Type Q, investigate whether the learner can exploit fact ordering, named entities or answer alternatives without understanding the target occurring in the question.

For Type S, investigate whether non-target clauses independently disclose the answer.

Validate interrogative transformations separately for:

- Target-form preservation.
- Semantic fidelity.
- Preservation of authentic linguistic context.
- Grammaticality.
- Naturalness.
- Suitability of the extracted question constituent.

Use deterministic validators for reliably decidable properties.

Use a separate language-model evaluation context for semantic and adversarial judgments. Withhold the generation arm, generation rationale and proposed answer during initial answerability evaluation where practicable.

Ask the evaluator to derive acceptable answers before inspecting the generated answer.

Do not treat self-evaluation or agreement between language models as independent proof of validity.

## 11. Independent blind review

Prepare shuffled review materials with no indication of the generating strategy, expected verdict or target provenance during initial answer elicitation.

Require the reviewer to record possible answers before seeing the proposed model answer.

Then assess:

- Grammatical correctness.
- Naturalness.
- Correctness and completeness of answers.
- Lexical necessity.
- Morphological necessity where claimed.
- Contextual ambiguity.
- Counterfactual sensitivity.
- Shortcut opportunities.
- Distractor effectiveness.
- Suitability for spoken conversational practice.

During a separate review stage, reveal the published source and evaluate whether any interrogative transformation has preserved its relevant linguistic construction sufficiently well.

Preserve disagreements and inconclusive decisions.

If independent review is unavailable, report only provisional automated results. Do not invent validation accuracy or pedagogical acceptance rates.

## 12. Measurements

Report results separately for each:

- Generation arm.
- Target placement.
- Semantic strategy.
- Part of speech.
- Sampling population.
- Source transformation category.

Collect at least:

- Number of requested target lemmas and forms.
- Number of targets with authentic source material.
- Number of candidate semantic contrasts.
- Number of attempted generations.
- Number of attempted interrogative transformations.
- Number of grammatical interrogative transformations.
- Degree of authentic sentence preservation.
- Number of interrogative transformations preserving the target form.
- Number of grammatical contrastive substitutions.
- Number of semantic answer-changing substitutions.
- Number of generated exercise families.
- Number of target-free distractors.
- Number passing deterministic checks.
- Number passing semantic checks.
- Number independently accepted, rejected or inconclusive.
- Number of unsupported targets.
- Reasons for rejection.
- Generation and validation time.
- Human review time.
- Actual model usage and financial cost, where applicable.

Calculate acceptance rates, coverage rates, cost per accepted family and time per accepted family where the denominators permit.

Report raw counts alongside percentages.

Retain unsupported and unsuccessful targets in the appropriate denominators.

Do not generalize from enriched samples to arbitrary Slovak vocabulary.

## 13. Separate model capability from software integration

The initial LLM-based experiment may be conducted using Codex itself as the generation model, where source permissions allow.

This can establish whether language-model reasoning is capable of producing promising exercises without requiring a new API integration.

Clearly distinguish:

- Interactive model-assisted generation.
- Automated batch generation.
- Reproducible provider integration.
- Unattended production generation.

Do not claim that an interactive experiment establishes the feasibility, cost or reliability of unattended production operation.

Record the model identity, prompts, permitted inputs, outputs and experimental conditions to the extent available.

Do not incur additional costs or transmit restricted linguistic materials without approval.

## 14. Research questions

The investigation must address:

1. Does LLM reasoning improve coverage over the deterministic baseline?
2. Does structured linguistic information improve LLM-generated exercise quality?
3. Which exercise-construction strategies generalize across previously unseen words?
4. Which interrogative transformations are most broadly applicable?
5. Can published declarative sentences be transformed into natural questions while preserving the target form and substantially preserving their original wording?
6. Are statement-target or question-target exercises easier to generate and validate?
7. Does allowing source-preserving interrogative transformations materially improve coverage?
8. How much authentic linguistic context is typically retained?
9. Which semantic defects remain most common?
10. Can independent adversarial evaluation detect these defects reliably?
11. Does the hybrid approach justify its additional complexity?
12. Is there evidence that a generalized semantic transformation catalogue should become part of the production engine?
13. What limitations remain before unattended exercise generation can be trusted?

## 15. Deliverables and execution

Produce:

- A frozen comparative experimental protocol.
- Versioned generation and evaluation prompts.
- Reproducible experimental inputs and outputs.
- Candidate, rejection and validation ledgers.
- Separate statement-target and question-target evaluation results.
- An evaluation of interrogative transformation strategies and source preservation.
- Blind review materials.
- Comparative measurements and failure analysis.
- Recommendations supported by experimental evidence.
- Proposed requirements or architectural changes where justified.

Begin with a read-only review and present a bounded investigation plan, proposed sample size, model access requirements, source permissions, anticipated costs and stopping conditions.

After approval, execute the experiment without undertaking substantial production development.

Prioritize actual semantic-generation evidence over new infrastructure.

A result demonstrating that the LLM approach is unsuccessful, uneconomical or no better than deterministic generation is an acceptable research outcome.

Stop after delivering the comparative evidence and recommendations. Await product-owner approval before further implementation.
