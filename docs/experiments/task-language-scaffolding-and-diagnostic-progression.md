
# Implementation milestone: Task-language scaffolding, purposeful distractors and diagnostic progression

## 1. Objective

Improve the existing experimental Slovak Vocabulary Builder in response to the product owner's actual listening experience.

The coat-hook exercise exposed a significant pedagogical defect: the learner can understand the target word yet fail an exercise because of ambiguous visual references, unfamiliar task language or uncertainty about what the exercise requires.

Address these problems systematically within the existing application.

The governing principle is:

The difficulty of understanding the target linguistic material should increase progressively. The difficulty of understanding the exercise mechanism should remain as low as practicable.

Preserve the long-term objective of understanding complex authentic published Slovak sentences.

## 2. Review existing evidence

Read:

- `coat-hook-strategy-report.md`
- The current application implementation.
- The progressive auditory scaffolding requirements.
- The exercise-group and targeted-distractor requirements.
- `docs/research/exercise-construction-strategy-catalogue.md`
- `docs/research/exercise-failure-mode-catalogue.md`
- Existing learner observations and independent evaluation records.

Reproduce the reported coat-hook problem before implementing changes.

Identify which defects arise from:

- Exercise construction.
- Distractor selection.
- Visual representation.
- Question wording.
- Task instructions.
- Preparation sequences.
- Validation.
- Adaptive progression.

Treat the product owner's reported experience as evidence of a problem, not merely as an unusual interpretation to be dismissed.

## 3. Distinguish sources of exercise difficulty

Represent and investigate the following distinct difficulties:

1. Recognizing the acoustic form of the target word.
2. Understanding its lexical meaning.
3. Recognizing its inflectional form.
4. Understanding its surrounding linguistic construction.
5. Understanding the contextual statement.
6. Understanding the question.
7. Understanding task instructions.
8. Interpreting the visual context.
9. Retaining relevant information in working memory.
10. Formulating and speaking an answer.
11. Hearing sufficiently intelligible synthesized speech.

Do not automatically attribute an incorrect response to insufficient understanding of the target word.

Where the cause cannot be established, retain uncertainty.

## 4. Independent scaffolding dimensions

Extend the progressive learning architecture to support three separate but related scaffolding dimensions.

### A. Target-language scaffolding

Progressively embed the target word-form in increasingly complex expressions and published sentences.

Preserve the exact target form and intended sense.

### B. Question-language scaffolding

Prepare the learner to understand the question independently of the target-bearing statement.

Where useful, generate progressively expanded versions of the question.

Identify unfamiliar question words, relative clauses, prepositional constructions and other linguistic material that may impede comprehension.

### C. Task-language scaffolding

Prepare the learner to understand what action or interpretive task the exercise requires.

Examples include:

- Inspecting an image.
- Comparing images.
- Interpreting successive states.
- Identifying a person or object.
- Identifying an action.
- Establishing temporal order.
- Comparing spatial relationships.
- Selecting the correct answer.
- Confirming or contradicting a proposition.

Do not treat these three dimensions as necessarily having the same difficulty or progression level.

A learner may be ready for a complex target-bearing sentence while still requiring a simple question.

## 5. Minimize unnecessary linguistic burden

When constructing an exercise, independently assess the complexity of its statement, question and answer.

If the target occurs in a complex published question, prefer a simple contextual statement where practicable.

If the target occurs in a complex published statement, prefer a simple question where practicable.

Avoid:

- Unnecessary subordinate clauses.
- Unfamiliar task-specific terminology.
- Artificial metalinguistic questions.
- Elaborate descriptions of what a picture or arrow represents.
- Excessively complicated invented contextual sentences.
- Introducing several unrelated linguistic challenges simultaneously.

This does not authorize excessive simplification of the authentic target-bearing construction.

Distinguish desirable complexity in published material from unnecessary complexity introduced by the exercise generator.

## 6. Reusable task-language inventory

Develop an initial inventory of useful Slovak task expressions.

Consider expressions such as:

- Pozri sa na obrázok.
- Čo vidíš?
- Kto je to?
- Čo je to?
- Kde je kabát?
- Čo sa stalo?
- Čo bolo najprv?
- Čo bolo potom?
- Ktorý obrázok?
- Je to pravda?

These are illustrative candidates, not an exhaustive or independently validated vocabulary list.

Investigate natural formulations with appropriate published linguistic evidence.

For each expression, record:

- Meaning.
- Grammatical construction.
- Intended task.
- Applicable exercise types.
- Potential ambiguity.
- Associated preparatory audio.
- Optional visual illustration.
- Alternative natural formulations.

Prefer expressions that are both useful within the application and relevant to ordinary Slovak conversation.

Avoid developing an unnecessarily artificial language of exercise instructions.

## 7. Task-language learning sequences

Construct short introductory or on-demand learning sequences for reusable task expressions.

Provide:

- Isolated word and phrase recordings where useful.
- Progressively expanded expressions.
- Examples illustrating the intended task.
- Short practice exercises.
- Optional pictures.
- Optional translations or transcripts.
- Simple comprehension checks.

Track familiarity with reusable task expressions separately from knowledge of the vocabulary currently being taught.

Do not require the learner to complete a comprehensive tutorial before using the application.

Introduce unfamiliar task expressions when they become relevant.

Avoid repeatedly teaching instructions that the learner already understands.

## 8. Explicit visual task representation

Extend the exercise model to distinguish visual task types.

Include at least:

- Inspection of a single object.
- Identification of a property.
- Identification of a spatial relationship.
- Comparison of simultaneous alternatives.
- Interpretation of successive states.
- Identification of a change.
- Interpretation of motion.
- Identification of temporal order.
- Selection of a scene satisfying a spoken description.

The visual representation must be appropriate to the intended task.

A picture designed for comparing successive states is not necessarily appropriate for answering an unrelated question about an intrinsic object property.

Do not automatically reuse an image merely because an earlier lexical exercise used it.

Select or construct visual material according to the information required by the question.

## 9. Visual referent grounding

For every visual exercise, establish precisely:

- Which object, participant, relationship or event is referenced.
- Whether the question refers to one image or several.
- Whether the images represent simultaneous alternatives or successive states.
- Which temporal state is relevant.
- Whether a visible property belongs to an object or to something associated with that object.
- What evidence determines the correct answer.

For example, distinguish:

- A coat stand.
- A coat hanging on the stand.
- A coat being put on.
- A coat being taken off.

Do not assume that a learner will interpret a visual referent in the same way as the author.

A question must not silently change the visual task without adequate preparation or grounding.

## 10. Represent actions dynamically where necessary

Preserve the product owner's earlier clarification that a single still image of someone with a garment halfway on or off cannot unambiguously distinguish putting it on from taking it off.

Investigate the simplest suitable representation:

- Single image.
- Before-and-after images.
- Ordered image sequence.
- Directional arrows.
- Simple animation.
- Short procedural video.

Prefer directly observable differences over arbitrary visual conventions.

Where arrows or other visual conventions are necessary, establish that the learner understands them before using them in assessment.

Do not confuse comprehension of a visual convention with comprehension of the Slovak target word.

## 11. Purpose-driven distractor generation

Treat distractor construction as an intelligent pedagogical operation rather than a requirement satisfied by inserting an arbitrary unrelated question.

For every targeted distractor, record:

- The guessing strategy it is intended to challenge.
- The information needed to answer correctly.
- Why the guessing strategy would fail or become insufficient.
- The appropriate visual or auditory context.
- The correct answer and acceptable alternatives.
- The relevant validation evidence.

Retain ordinary unrelated controls where useful for concealing target status and varying the learning experience.

However, distinguish general filler controls from deliberately constructed adversarial counterexamples.

Do not claim that an arbitrary target-free exercise defeats a particular guessing strategy unless the relationship is demonstrated.

## 12. Independent variation of visual properties

Where visual scenes are shared between lexical exercises and distractors, vary irrelevant properties independently of the lexical distinction.

Examples include:

- Colour of clothing.
- Presence of furniture.
- Position of objects.
- Identity of participants.
- Background characteristics.
- Number of objects.
- Presence or absence of a particular object.

Construct questions whose answers depend on these independently varied properties.

For example:

- Visí na vešiaku kabát?
- Je kabát červený?
- Je na obrázku stolička?
- Je vešiak vľavo od dverí?

These examples require appropriate scenes and independent linguistic review.

They must not simply be inserted into existing image groups without checking their referents and evidence.

Avoid systematic correlations between visual properties, target lexical alternatives and correct answers.

## 13. Preserve exercise-group validation

The product owner's original group-level validation principle remains fundamental.

An exercise group should contain deliberately constructed exercises that cause plausible comprehension-bypassing strategies to fail.

Do not require each individual exercise to defeat every possible guessing strategy.

However, each individual exercise must remain grammatically valid, semantically valid, unambiguous and answerable.

Distinguish:

- A valid exercise vulnerable to an identified shortcut.
- A targeted counterexample that defeats that shortcut.
- A defective or ambiguous exercise.
- A general unrelated control.
- An unresolved group-level vulnerability.

An invalid exercise cannot serve as a valid counterexample merely because a guessing strategy produces an incorrect answer.

## 14. Blind visual and linguistic evaluation

Extend independent evaluation to require reviewers to identify not only the intended answer but also the evidence they used.

Where applicable, ask reviewers to record:

- The object or participant selected.
- The relevant image.
- The relevant temporal state.
- The interpreted transition.
- The applicable spatial relationship.
- Their interpretation of the task.
- Alternative plausible referents.
- Alternative plausible answers.
- Whether examining different panels would change the answer.

Review visual material independently of generator
