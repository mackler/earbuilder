
# Implementation: Word-centred learning and progression

## 1. Fundamental product requirement

The Slovak Vocabulary Builder is a word-centred application, not a topic-centred language course.

The product owner encounters a Slovak word that they wish to learn, enters that word into the application and receives listening and speaking material covering its applicable senses and inflected forms.

The current home screen presents activities:

- Getting dressed.
- Relative position.
- Starting operations.

These are useful contexts for exercise construction, but they must not be the principal units through which the learner navigates the application.

Reorganize the application around the Slovak vocabulary being learned.

## 2. Vocabulary home screen

Replace “Choose a listening path” with a vocabulary-oriented home screen.

Provide:

- An input for entering a new Slovak word.
- A searchable list of previously entered words.
- An indication of learning progress for each word.
- Access to available senses and inflected forms.
- An indication of whether learning material is available, incomplete or awaiting generation.
- A means of resuming unfinished learning.

Display Slovak headwords as the primary identifiers.

Do not require the learner to know which general activity or semantic category a word belongs to before locating it.

Where useful, secondary descriptions may identify meanings, parts of speech or contextual applications.

## 3. Accept both lemmas and inflected forms

Allow the learner to enter either a dictionary headword or an encountered inflected form.

For example:

- *otvoriť*
- *otvorili*
- *otvoríme*
- *ruku*
- *rukami*

Use the existing morphological resources to identify possible analyses and corresponding lemmas.

Where the entered spelling admits multiple interpretations, allow the learner to select the intended word or grammatical analysis.

Do not silently choose an uncertain interpretation.

Retain the particular encountered form so that learning can begin with the form that prompted the vocabulary request.

## 4. Reorganize the existing learning material

Associate every existing learning sequence and exercise group with explicit vocabulary information:

- Target lemma.
- Target lexical sense.
- Exact target inflected form.
- Grammatical features.
- Contrasting words.
- Published-source provenance.

For example:

- The dressing material concerns *obliecť* and its contrast with *vyzliecť*.
- The factory material concerns *otvoriť* and its contrast with *zatvoriť*.
- The relative-position material should be categorized according to its actual target vocabulary.

Do not infer the exact target lemma or form solely from the activity label. Inspect the existing structured exercise data.

A word may be taught using multiple themes, situations, published sentences and visual contexts.

Likewise, one contextual scene may support exercises for multiple words.

Do not make the contextual activity the primary owner of the vocabulary material.

## 5. Vocabulary hierarchy

Establish an explicit conceptual hierarchy:

1. Vocabulary lemma.
2. Lexical sense.
3. Inflected form.
4. Learning sequence.
5. Complexity level.
6. Exercise group.
7. Individual exercise permutation.

Accommodate relationships that do not fit a strict tree, including syncretic word-forms, exercises covering multiple grammatical interpretations and shared lexical contrasts.

Do not require every conceptual element to correspond to a separate database table.

Prefer a strongly typed domain model appropriate to the existing Haskell architecture.

## 6. Word overview

Provide a word overview displaying:

- The lemma.
- Part of speech.
- Available meanings.
- Relevant grammatical characteristics.
- Applicable inflected forms.
- Available published examples.
- Existing learning sequences.
- Completed learning material.
- Outstanding coverage.
- Recommended next learning activity.

Use the existing priority dictionaries and morphological resources where authorized and available.

Do not present an invented definition or unverified grammatical inventory as authoritative dictionary information.

Distinguish identified forms from forms for which valid exercises have actually been generated.

## 7. Inflectional progress

The product owner's long-term objective is exhaustive coverage of applicable inflected forms.

Provide an inventory showing the status of each form or grammatical feature combination.

Distinguish:

- Not yet investigated.
- Identified by morphological analysis.
- Published examples available.
- Learning material available.
- Preparation in progress.
- Comprehension assessment in progress.
- Unaided comprehension demonstrated on available material.
- Transfer assessment completed.
- Grammar-only coverage.
- Missing or awaiting additional material.

Where identical spellings correspond to multiple grammatical interpretations, retain the relevant distinctions without unnecessarily duplicating identical audio practice.

Do not confuse successful completion of a single exercise group with completion of the entire word.

## 8. Retain learning sequences as an internal pedagogical concept

A learning sequence is still valuable.

It represents progression from a distinguishing word or expression through increasingly complex linguistic material to authentic published sentences and unfamiliar transfer material.

However, it belongs within the learning programme for a vocabulary item.

Do not use “learning path” as a synonym for a general activity such as getting dressed.

The learner should be able to select a word and, where appropriate, choose among multiple learning sequences for its senses and inflected forms.

Use clear learner-facing terminology such as:

- Start learning.
- Continue learning.
- Practise this form.
- More difficult sentences.
- Test with unfamiliar sentences.
- Practise another form.

## 9. Incremental difficulty progression

Preserve previously established requirements for progressive auditory scaffolding.

Prefer small increases in linguistic complexity, adding only a few words between adjacent preparatory expressions where linguistically sensible.

Continue to support:

- Isolated words.
- Short expressions.
- Progressively expanded phrases and clauses.
- Complete published sentences.
- Increasingly complex comprehension exercises.
- Transfer exercises.

Allow the number of stages to vary according to the target linguistic material and learner performance.

Do not require every word to follow an identical number of stages.

## 10. Explicit advancement

The product owner has reported uncertainty about what happens when all exercise permutations in a group have been encountered.

Make advancement explicit and understandable.

Distinguish:

- All permutations encountered.
- All permutations answered correctly.
- All required permutations answered correctly without assistance.
- Completion of the current complexity level.
- Completion of the learning sequence.
- Completion of the current inflected form.
- Progress across the complete lemma.

After completion of a group, present suitable next actions:

- Continue to a more difficult level.
- Test with unfamiliar sentences.
- Practise another inflected form.
- Repeat the current group.
- Return to preparation.
- Return to the word overview.

Where adaptive progression is enabled, recommend an appropriate next action and briefly explain the basis for the recommendation.

Allow manual override.

Do not leave the learner cycling indefinitely through an exhausted collection of permutations.

## 11. Separate replay from advancement

Clearly distinguish:

- Replay the current prompt.
- Attempt the next exercise.
- Continue to the next difficulty level.
- Repeat the current group.
- Select another inflected form.

The function of “Play prompt” should be unambiguous.

Do not silently alternate between replaying the same exercise and selecting another exercise based on hidden state.

Retain the completed exercise and its feedback until the learner deliberately advances or uses an explicit auto-advance preference.

## 12. Adaptive scheduling

Extend the existing adaptive progression mechanism to operate within a word-centred learning programme.

Consider:

- Current lexical sense.
- Inflected form.
- Complexity level.
- Unaided comprehension.
- Assistance usage.
- Exposure to distinct permutations.
- Exposure to targeted distractors.
- Previous transfer performance.
- Reported causes of difficulty.

Avoid repeatedly presenting only the subset of exercises that the learner already answers correctly.

Ensure that the learner encounters the counterexamples necessary to defeat known guessing strategies.

A failure on an arbitrary or unrelated distractor must not automatically be treated as failure to understand the target word.

Preserve the distinction between target vocabulary difficulties, surrounding vocabulary difficulties, question comprehension, visual ambiguity and audio-quality problems.

## 13. Handling missing learning material

The application must distinguish “not learned” from “not yet generated”.

When the learner requests a word or inflected form for which no suitable material exists:

- Display the available linguistic information.
- Identify missing published examples or exercise coverage.
- Offer to request or initiate exercise construction.
- Support the existing agent-assisted authoring workflow.
- Preserve incomplete generation attempts and explicit abstentions.

Do not represent three pre-generated demonstration sequences as the complete available vocabulary-learning programme.

Do not pretend that autonomous exercise generation is available if it has not been implemented.

Where necessary, provide a structured construction request that can be processed by Codex and subsequently imported.

## 14. Contextual relevance and distractors

Preserve the existing pedagogical role of target-free distractors.

However, distinguish deliberate unrelated controls from arbitrary filler.

The factory exercise group currently includes:

“Bratia pracovali spolu. Pracoval každý sám?”

The implementation report identifies this as a separate vignette testing *spolu* versus *sám*.

Although this may be linguistically valid, reconsider whether it is useful within the learning programme for *otvoriť*.

Prefer contextually related distractors when they can serve the same pedagogical purpose.

Do not require all distractors to share the target topic, since predictable topical relationships could themselves introduce shortcuts.

Document each distractor's intended purpose privately.

## 15. Preserve existing usability improvements

Retain:

- Direct selection of pictures.
- Persistent submitted answers.
- Clearly labelled prompt-text controls.
- Correct transcripts for the active permutation.
- Audible correct and incorrect feedback.
- Prominent visual feedback.
- Stable button positions.
- Configurable response pauses.
- Independent speaking-rate recordings.
- Word-separated speech.
- Multiple interchangeable voices.
- The preferred male Slovak voice as default.
- Optional written assistance.
- Distinct accounting of assisted and unaided performance.

Do not regress these features while reorganizing navigation.

## 16. Preserve published-source requirements

Continue to prioritize:

- JÚĽŠ SAV dictionaries.
- Slovak National Corpus.
- Krížom-krážom.
- Lingea dictionaries.
- slovake.eu.
- Original Slovak dramatic dialogue.

Preserve authentic published wording and provenance wherever practicable.

A word-centred organization must not lead to reliance exclusively on synthetic example sentences.

Retain dictionary-guided retrieval and the distinction between preparatory adaptations and strict lexical-substitution variants.

## 17. Vertical-slice demonstration

Demonstrate the complete revised workflow using existing vocabulary material.

The product owner must be able to:

1. Locate a Slovak word by entering its lemma or an available inflected form.
2. Inspect its morphological inventory.
3. Identify which forms already have learning material.
4. Select a form.
5. Begin or resume its preparatory learning.
6. Progress through increasingly complex expressions.
7. Complete an exercise group.
8. Understand the reason for the recommended next action.
9. Advance to more difficult material where available.
10. Identify whether unfamiliar transfer material is available.
11. Select another inflected form.
12. Identify forms that still require generated exercises.
13. Return to the vocabulary overview.

Where existing demonstration material is insufficient to exercise the complete workflow, add a small amount of appropriate material or explicitly demonstrate the missing-material state.

Do not fabricate learning progress or successful pedagogical validation.

## 18. Acceptance criteria

The milestone is complete when:

- The principal navigation is organized around Slovak words.
- Activity labels are no longer the main entry points.
- Existing learning sequences are associated with their actual target lemmas and forms.
- The learner can enter a new vocabulary item.
- Available and missing inflectional coverage can be inspected.
- Existing learning material remains usable.
- Group completion and advancement are explicit.
- Replay and advancement have distinct behaviours.
- The learner can move between available difficulty levels and inflected forms.
- Missing material is reported honestly.
- Learning progress persists across sessions.
- Existing audio and interaction improvements remain functional.
- Relevant automated and interactive tests pass.

## 19. Deliverables

Produce:

- Updated working application.
- Word-centred home screen.
- Vocabulary overview.
- Morphological coverage display.
- Explicit progression controls.
- Persistent learning progress.
- Integration with the existing agent-assisted generation workflow.
- Relevant regression tests.
- Updated user documentation.
- A concise implementation report.

The application must increasingly resemble a personal vocabulary-building tool rather than a collection of demonstrations organized around general conversational activities.
