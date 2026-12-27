
# Implementation extension: Progressive auditory scaffolding and adaptive learning

## 1. Motivation

The product owner has listened to the audio generated during the previous experiments.

The principal difficulty observed is that the sentences are often too long and linguistically demanding for the learner to recognize the distinguishing target expression.

This is evidence of a significant pedagogical limitation that was not adequately captured by previous automated evaluations.

The objective of understanding complex, authentic, published Slovak sentences remains unchanged.

The application must provide a systematic and adaptive path from understanding isolated lexical items and short expressions to understanding those same items embedded in complex published sentences.

Progressive auditory scaffolding is a central product requirement, not an optional presentation feature.

## 2. Relationship to existing requirements

Read and retain the requirements in:

- `experimental-vocabulary-builder-implementation.md`
- `docs/research/exercise-construction-strategy-catalogue.md`
- `docs/research/exercise-failure-mode-catalogue.md`

Incorporate the product owner's clarification that:

- Lexical comprehension is the primary objective.
- Purely morphological exercises are permitted exceptions.
- Listening comprehension has priority over speaking.
- Exercise groups and their deliberately constructed distractors are fundamental units of pedagogical validation.
- Understanding complex authentic Slovak sentences remains an ultimate objective.
- The application should adapt the progression of exercises to the learner's demonstrated comprehension.

This extension supplements the previous implementation milestone.

Where the previous prompt defers adaptive progression to a subsequent milestone, supersede that recommendation. Implement a modest but functional adaptive progression mechanism now.

## 3. Distinguish preparatory material from comprehension exercises

Introduce an explicit distinction between:

### Preparatory listening material

Audio and optional visual material intended to familiarize the learner with:

- The sound of a target word.
- Its exact inflected form.
- Its meaning.
- Contrasting words.
- Characteristic phrases.
- Its occurrence within increasingly complex expressions.

Preparatory material need not follow the statement–question–answer format.

It may explicitly identify the target word, demonstrate its meaning, repeat important expressions and provide translations or written explanations.

### Comprehension exercises

Exercises intended to obtain evidence of comprehension.

These retain the established structure:

1. Spoken statement.
2. Spoken question.
3. Response pause.
4. Spoken correct answer.

Their construction and validation must continue to respect the project's pedagogical requirements.

Do not count successful recognition of explicitly presented preparatory material as independent evidence of comprehension.

### Exercise groups

Collections of contrastive exercises, contextual variations and targeted distractors designed to defeat identified nonsemantic answering strategies.

### Learning sequences

Ordered or adaptively navigated collections of preparatory material and exercise groups that guide the learner from initial lexical acquisition to comprehension of authentic complex sentences.

## 4. Progressive expression expansion

Investigate and implement support for learning sequences in which an exact target word-form is progressively embedded in increasingly complex expressions.

An illustrative sequence is:

| Level | Target expression | Contrasting expression |
|---|---|---|
| 1 | obliecť | vyzliecť |
| 2 | obliecť si | vyzliecť si |
| 3 | Čo si obliecť? | Čo si vyzliecť? |
| 4 | Čo si máš obliecť? | Čo si máš vyzliecť? |
| 5 | Čo si máš obliecť pred odchodom? | Čo si máš vyzliecť pred odchodom? |
| 6 | Stále by ti hovorili, kam máš ísť a čo si máš obliecť. | Stále by ti hovorili, kam máš ísť a čo si máš vyzliecť. |

Treat this as an illustrative construction requiring linguistic review, not a validated template universally applicable to Slovak vocabulary.

The target-bearing sentence at the final level is drawn from previously investigated published material.

Investigate constructing such sequences by working backwards from suitable published sentences.

Identify meaningful smaller expressions containing the exact distinguishing word-form and progressively restore surrounding linguistic material.

Consider:

- Individual words.
- Reflexive verb constructions.
- Collocations.
- Prepositional phrases.
- Noun phrases.
- Verb phrases.
- Simple clauses.
- Embedded clauses.
- Coordinate clauses.
- Subordinate clauses.
- Complete published sentences.

Do not assume that every target-bearing sentence admits a naturally nested sequence.

Where extraction alone produces ungrammatical or unnatural expressions, permit explicitly recorded minimal adaptations.

Do not silently change the exact inflected form being taught.

Preserve the relevant contextual sense throughout the learning sequence.

Avoid introducing surrounding constructions that unintentionally change the word's meaning.

## 5. Progressive semantic contrast

Where practicable, maintain corresponding contrastive expressions at every level of the progression.

The learner should be able to hear how the same lexical distinction persists as the surrounding expressions become more complex.

For example, an initial distinction between two contrasting verbs should remain observable when those verbs occur in phrases, clauses and full published sentences.

Investigate whether more than two lexical alternatives are useful for particular semantic categories.

Do not force a contrast to remain unchanged across every level if it becomes grammatically incompatible, unnatural or semantically inappropriate.

Record the reason for any change of contrast.

Maintain the distinction between:

- Preparatory adaptations.
- Interrogative transformations.
- Strict controlled lexical substitutions.
- Independently retrieved published examples.

## 6. Visual continuity across learning levels

The product owner particularly supports the use of consistent images across successive levels of a learning sequence.

Investigate and implement support for a visual scene or set of images that remains substantially unchanged while the spoken expressions become progressively more complex.

For example, two images may establish the meanings of contrasting actions.

The same images can subsequently accompany:

1. Isolated target words.
2. Short phrases.
3. Simple questions.
4. More complex questions.
5. Embedded clauses.
6. Complete published sentences.

The objective is to reinforce the persistence of the underlying meaning while increasing linguistic complexity.

Select images that depict the intended semantic distinction directly wherever possible.

Avoid unnecessarily arbitrary mappings between concepts and colours, symbols or objects.

Where a single static image is inadequate, consider:

- Contrasting images.
- Before-and-after images.
- Sequences of images.
- Simple diagrams.
- Original procedurally rendered scenes.

Maintain visual continuity during preparatory learning when beneficial.

Do not assume that the same images must be retained across all subsequent assessments.

## 7. Visual variation during assessment

Distinguish visual reinforcement during learning from visual memorization during assessment.

An assessment group should investigate whether the learner understands the spoken word independently of a particular image.

Where applicable, independently vary:

- The depicted participants.
- Objects.
- Colours.
- Locations.
- Visual arrangement.
- Clothing.
- Viewpoint.
- Image composition.
- Irrelevant background characteristics.
- The association between contextual facts and entities.

Reuse familiar images with different questions and correct answers.

Introduce previously unseen images that express the same underlying semantic relationship.

Include unrelated distractors using familiar images.

Record which visual associations were deliberately maintained for learning and which were independently varied for assessment.

A learner who has memorized an image–answer association should encounter exercises where that association predicts an incorrect answer.

## 8. Progressive exercise complexity

Construct comprehension exercises at different degrees of linguistic and contextual complexity.

Do not restrict progression to the length of the target-bearing expression.

The difficulty of the statement, question and required answer should be controllable independently.

For example:

### Introductory exercise

Very short spoken context and a direct question.

### Intermediate exercise

A context containing multiple relevant facts and a question requiring lexical discrimination.

### Advanced exercise

A substantially preserved published construction embedded in natural conversational language.

### Transfer exercise

A previously unheard published sentence testing the same word-form or meaning in a different context.

Retain the established contrastive and distractor-group requirements at all assessment levels.

Do not require preparatory examples to satisfy independent assessment criteria.

Do not classify an example that supplies its own answer as evidence of lexical comprehension merely because it is useful during learning.

## 9. Independent dimensions of listening difficulty

Represent difficulty as a collection of potentially independent characteristics rather than assuming that sentence length alone determines difficulty.

Consider at least:

- Length of the target-bearing expression.
- Statement length.
- Question length.
- Target position within the spoken utterance.
- Number of clauses.
- Syntactic embedding.
- Complexity of surrounding grammatical constructions.
- Familiarity of surrounding vocabulary.
- Number of competing contextual facts.
- Distance between relevant information and the question.
- Working-memory demands.
- Required semantic inference.
- Speech rate.
- Response time.
- Acoustic variation.
- Availability of visual information.
- Availability of written assistance.

Distinguish measurable characteristics from estimated learner difficulty.

Do not claim that an automatically calculated difficulty score accurately predicts an individual's experience without validation.

Allow the learner's recorded performance to override initial difficulty estimates.

Preserve the complexity of authentic published sentences as an eventual learning objective, while minimizing unnecessary complexity in invented supporting sentences.

## 10. Focused auditory attention

The generator should identify the auditory expression whose comprehension distinguishes the intended answers.

This may be:

- A single word.
- An inflected form.
- A collocation.
- A multiword expression.
- An idiomatic construction.
- A grammatical feature.
- A clause containing the distinguishing semantic relationship.

Generate separately playable preparatory recordings of that expression.

Where a larger construction is essential to the meaning, do not misleadingly isolate a single word and claim that it expresses the same information.

Distinguish comprehension of a word in isolation from comprehension of its meaning in a particular construction.

## 11. Audio asset generation

Extend the existing speech-generation pipeline to support independently playable audio assets for:

- Isolated target words.
- Contrasting words.
- Short phrases.
- Progressively expanded expressions.
- Complete published sentences.
- Individual statements.
- Individual questions.
- Individual answers.
- Complete statement–question–answer exercises.

Investigate both:

1. Independently synthesized recordings of shorter expressions.
2. Clips extracted from recordings of longer expressions.

The second technique should be used only where reliable alignment makes it possible to identify appropriate audio boundaries.

Do not assume that isolated synthesis reproduces the pronunciation, rhythm or intonation of the same expression in continuous speech.

Where practicable, preserve both forms of exposure.

Use existing local speech synthesis and media-processing components.

Support caching and reuse of identical audio assets.

Maintain source, voice, synthesis configuration, playback speed and transformation provenance.

## 12. Graduated listening assistance

Implement assistance that can be revealed or invoked progressively.

Possible assistance includes:

- Replay the complete exercise.
- Replay the statement independently.
- Replay the question independently.
- Replay at a reduced speech rate.
- Play a shorter relevant expression.
- Play the distinguishing phrase.
- Play the isolated target word.
- Display a relevant picture.
- Reveal the written target word.
- Reveal the written phrase.
- Reveal the full transcript.
- Provide a definition or translation.

The precise sequence of assistance need not be identical for every exercise.

Prefer aural and visual assistance before written assistance, in accordance with the product owner's preferences.

Do not automatically display written transcripts during ordinary listening exercises.

The learner should be able to request assistance when necessary.

Record the assistance actually required.

Assisted answers must not be treated as equivalent to unaided answers.

Distinguish assistance used during preparatory learning from assistance used during assessment.

## 13. Learning mode and assessment mode

Implement a clear conceptual and operational distinction between learning and assessment.

### Learning mode

May:

- Identify the word being taught.
- Present meanings explicitly.
- Present contrasting expressions side by side.
- Reuse images.
- Repeat recordings.
- Reveal scaffolding.
- Display transcripts when requested.
- Provide immediate corrective feedback.
- Guide progression through increasingly complex linguistic material.

### Assessment mode

Should:

- Conceal target, contrast and distractor status.
- Mix appropriate exercises.
- Avoid presenting preparatory hints automatically.
- Include independently varied contextual and visual information.
- Include targeted distractor exercises.
- Record unaided responses and uncertainty.
- Record assistance separately.
- Include previously unheard sentences.
- Examine generalization.

The same underlying audio asset may be used in both modes, but the pedagogical claims differ.

Do not confuse success during guided learning with unassisted assessment.

## 14. Adaptive progression

Implement an initial practical adaptive progression mechanism.

The product owner explicitly supports this feature.

The application should select subsequent exercises or preparatory material in response to demonstrated comprehension.

Support progression between:

1. Isolated lexical recognition.
2. Short expressions.
3. Simple comprehension exercises.
4. Intermediate linguistic complexity.
5. Complex authentic published constructions.
6. Generalization to unfamiliar contexts.

These are conceptual levels, not a mandatory six-level sequence for every word.

Allow multiple paths through the material.

Do not require the learner to complete unnecessary introductory stages for already familiar vocabulary.

Allow the learner to move backwards, repeat a stage, request assistance or deliberately attempt more advanced material.

A failure at an advanced level should not automatically be interpreted as failure to understand the target word itself.

Investigate whether the difficulty arose from:

- Failure to recognize the spoken word.
- Failure to understand its meaning.
- Failure to recognize the inflected form.
- Unfamiliar surrounding vocabulary.
- Difficulty following the syntax.
- Excessive working-memory demands.
- Insufficient response time.
- Ambiguity in the exercise.
- Inadequate audio quality.

Adapt subsequent material accordingly.

## 15. Initial adaptation policy

Begin with a simple, transparent, configurable policy rather than a sophisticated statistical learning model.

For example:

- Successful unaided comprehension across varied exercises permits advancement.
- Successful comprehension only after assistance suggests further practice at the current level.
- Repeated difficulty understanding a complex expression suggests returning to shorter expressions containing the same target.
- Difficulty with surrounding vocabulary suggests simplifying the supporting context.
- Difficulty recognizing the target word acoustically suggests additional focused listening clips.
- Successful performance on familiar material but failure on unfamiliar contexts suggests additional generalization exercises.

Require evidence from multiple meaningfully varied exercises before treating a learning stage as completed.

Do not promote the learner merely for repeatedly answering the same memorized exercise correctly.

Make progression thresholds configurable.

Document any provisional numerical thresholds as engineering choices rather than scientifically established mastery criteria.

Avoid premature optimization of the adaptation algorithm.

Keep the adaptation policy replaceable as actual learner evidence accumulates.

## 16. Adaptation at the level of linguistic competencies

Where practical, maintain separate learning state for:

- Lexical meaning.
- Recognition of particular inflected forms.
- Contextual word senses.
- Auditory recognition.
- Complex-sentence comprehension.
- Resistance to known guessing strategies.
- Spoken lexical retrieval.
- Generalization across contexts.

Do not treat vocabulary knowledge as a single undifferentiated score.

A learner may understand the isolated word but fail to recognize it in continuous speech.

A learner may recognize the infinitive but struggle with a particular conjugated form.

A learner may understand one meaning but not another.

The adaptive workflow should accommodate such distinctions, while avoiding excessive complexity in the initial implementation.

## 17. Preserve exercise-group adversarial validation

Adaptive progression must not undermine the previously established role of exercise groups.

At each relevant assessment stage, maintain appropriate:

- Strict lexical contrasts.
- Contextual variations.
- Target-free distractors.
- Counterexamples to identified guessing strategies.

An exercise group should defeat plausible comprehension-bypassing strategies across its constituent exercises.

Do not require every individual exercise to rule out every isolated shortcut.

However, do not allow the adaptive scheduler to repeatedly present only the subset on which a particular shortcut succeeds.

Record which counterexamples and independent variations the learner has actually encountered.

Distinguish an authored group that defeats a guessing strategy from a learner presentation history that has not yet exposed the relevant counterexamples.

## 18. Generalization and withdrawal of scaffolding

The eventual objective is understanding the target word in unfamiliar naturally occurring Slovak sentences.

Investigate gradual withdrawal of:

- Familiar imagery.
- Explicit contrasts.
- Preparatory target clips.
- Reduced playback speed.
- Simplified contextual sentences.
- Written transcripts.
- Familiar exercise constructions.

Introduce previously unheard published sentences containing the same target inflected form and intended meaning.

Where possible, vary speakers, sentence constructions, contextual vocabulary and semantic surroundings.

Assess whether learning transfers beyond the particular sequence used to introduce the word.

Do not claim successful generalization merely because the learner can understand the final sentence after repeatedly hearing its preparatory stages.

## 19. Authoring workflow

Extend the intelligent authoring workflow so that an agent can construct complete learning sequences.

The agent should be able to:

1. Select a target lemma, sense and exact inflected form.
2. Retrieve promising published sentences.
3. Identify distinguishing expressions.
4. Derive progressively expanded preparatory expressions.
5. Identify suitable lexical contrasts.
6. Design a consistent visual representation where useful.
7. Construct comprehension exercises at different complexities.
8. Construct targeted distractors.
9. Generate audio assets.
10. Validate source fidelity and linguistic naturalness.
11. Identify possible working-memory burdens.
12. Construct unfamiliar transfer exercises.
13. Revise the sequence in response to learner feedback.

Do not require fully autonomous sequence construction at this milestone.

Support structured proposals produced by an intelligent agent and subsequently imported, validated and edited by the application.

Keep the design compatible with increasing automation.

## 20. Typed domain model

Extend the Haskell domain model to distinguish appropriate concepts for:

- Preparatory audio assets.
- Published occurrences.
- Derived expressions.
- Expression-expansion relationships.
- Visual assets.
- Exercise groups.
- Learning sequences.
- Difficulty characteristics.
- Assistance actions.
- Learner responses.
- Learning state.
- Progression policies.
- Progression decisions.
- Assessment outcomes.
- Generalization evidence.

Use explicit types to distinguish guided recognition, assisted comprehension, unaided comprehension and independently assessed transfer.

Do not prematurely prescribe database schemas based solely on these conceptual distinctions.

Prefer the simplest persistent representation that supports the required workflow and future research.

## 21. Update the durable research catalogues

Extend the construction catalogue with a distinct category of scaffolding strategies.

Include:

- Progressive expression expansion.
- Backward decomposition of published sentences.
- Progressive contextual expansion.
- Independent simplification of statements and questions.
- Consistent visual grounding.
- Visual substitution for spoken contextual information.
- Focused auditory repetition.
- Reduced speech rate.
- Incremental transcript disclosure.
- Gradual withdrawal of assistance.
- Adaptive progression.

Extend the failure-mode catalogue with pedagogical and adaptation-related failures, including:

- Excessive auditory working-memory demands.
- Excessive surrounding vocabulary difficulty.
- Progression that introduces too many new distinctions simultaneously.
- Misleading extraction of incomplete expressions.
- Loss of grammatical or semantic meaning during simplification.
- Unintended changes of sense across stages.
- Visual memorization.
- Dependence on preparatory hints.
- Failure to withdraw scaffolding.
- Premature advancement.
- Unnecessary repetition.
- Mistaking assisted comprehension for independent comprehension.
- Mistaking memorized exercises for transferable knowledge.
- Adaptive selection that unintentionally omits necessary distractors.

Record the product owner's listening experience as observational evidence motivating these additions.

Do not retrospectively alter earlier experimental results to imply that these defects were measured when they were not.

## 22. Demonstration vertical slice

Construct a small playable demonstration containing complete progressive learning sequences for several representative word-forms.

Include at least:

- One lexical contrast between physical actions.
- One spatial or physical-property distinction suited to visual representation.
- One word or construction involving less directly observable semantic information.

For at least one sequence, use the same visual scene or pair of complementary images throughout successive preparatory levels.

Then introduce assessment variations and distractors that prevent fixed image–answer associations.

Each demonstration sequence should contain:

- Isolated target and contrast recordings.
- Progressively expanded expressions.
- Short comprehension exercises.
- More complex comprehension exercises.
- At least one substantially preserved published target-bearing sentence.
- Deliberately constructed distractors.
- Optional assistance.
- Independently varied assessment material.
- Previously unheard transfer material where available.

Demonstrate adaptive progression through simulated or recorded learner responses.

Do not represent simulated responses as actual learning evidence.

Prepare the demonstration for the product owner's actual listening evaluation.

## 23. Acceptance criteria

The extended milestone is complete when:

- The product owner can navigate progressively from a distinguishing word or expression to a complex published sentence.
- Preparatory clips and complete exercises are independently playable.
- Visual assets can be reused consistently across preparation stages.
- Visual assessment variants can defeat simple image–answer associations.
- Exercises are available at multiple meaningful degrees of complexity.
- Statements, questions and complete exercises can be replayed separately.
- Response pauses and playback rates are configurable.
- Written assistance is optional.
- Assistance usage is recorded.
- Learning and assessment modes are distinguishable.
- The application can adapt progression using learner responses.
- The learner can override progression decisions.
- Adaptive decisions are reproducible and explainable.
- Exercise-group distractor coverage is preserved during assessment.
- Published-source fidelity and exact target-form requirements remain intact.
- Learning progress and outstanding coverage are inspectable.
- The research catalogues incorporate the new findings.
- Relevant automated tests and user documentation are provided.

Do not claim that the adaptive progression mechanism has been empirically optimized.

Do not claim that successful completion of a demonstration establishes language acquisition.

## 24. Scope control

Integrate these requirements into the existing experimental application rather than creating another disconnected research prototype.

Prefer:

- A small functional vertical slice.
- Reuse of existing Haskell, linguistic and media-processing components.
- A minimal local playback interface.
- Replaceable adaptation policies.
- Strongly typed data and explicit validation.
- Reproducible experimental records.
- Progressive improvement based on actual learner feedback.

Do not require advanced speech recognition, sophisticated psychometric modelling, commercial language-learning infrastructure or a polished production interface.

If the complete extension cannot be implemented in a reasonable increment, prioritize a working progressive learning sequence, manual assistance controls and basic adaptive advancement and retreat.

## 25. Deliverables

Produce:

1. Updated experimental application.
2. Progressive learning-sequence data model.
3. Preparatory audio-generation workflow.
4. Visual-continuity and visual-variation support.
5. Graduated listening assistance.
6. Basic adaptive progression mechanism.
7. Learning and assessment modes.
8. Playable demonstration sequences.
9. Updated construction-strategy catalogue.
10. Updated failure-mode catalogue.
11. Relevant regression tests.
12. Updated architectural decisions where necessary.
13. User instructions.
14. A milestone report identifying demonstrated functionality and remaining limitations.

The immediate objective is to enable the product owner to learn vocabulary through a sequence of increasingly demanding auditory experiences rather than confronting the full complexity of published Slovak sentences before the distinguishing expressions have been learned.

The ultimate objective remains independent comprehension of authentic, naturally complex conversational Slovak.


When generating visual learning material, distinguish static properties from dynamic processes.

A single image may be insufficient to represent an action that is visually indistinguishable from its reverse at an intermediate stage.

Examples include:

- obliecť / vyzliecť
- vojsť / vyjsť
- otvoriť / zatvoriť
- nastúpiť / vystúpiť
- zdvihnúť / položiť
- dať / dostať
- pridať / odobrať
- pribudnúť / ubudnúť

Investigate using:

- Before-and-after images.
- Ordered sequences of images.
- Directional arrows where appropriate.
- Simple animations.
- Short procedurally generated video clips.

Select the simplest representation that establishes the intended semantic distinction unambiguously.

Where contrasting actions are reversals of one another, investigate reusing the same visual assets in reverse chronological order.

This could improve experimental control, visual consistency and computational efficiency.

Validate the visual material independently of its accompanying Slovak text. Ask an evaluator to describe what happened using only the visible information and determine whether competing interpretations remain possible.

Do not assume that an image depicts an action merely because the generation prompt specified that action.

Add temporal and directional visual ambiguity to the exercise-failure-mode catalogue, with representative positive and negative examples.

Support sequential images and animation in the visual-context architecture without requiring sophisticated generative video technology in the initial implementation.
