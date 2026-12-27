
# Implementation: Listening interface and feedback improvements

## 1. Objective

Improve the usability of the existing Slovak Vocabulary Builder in response to the product owner's actual listening experience.

Implement these changes in the existing application. Do not create a separate prototype or unnecessarily redesign unrelated functionality.

Preserve the progressive learning, adaptive progression, exercise-group validation and multiple-voice architecture.

## 2. Clear access to the currently playing transcript

The current assistance controls do not make it obvious which button reveals the text of the audio played by “Play prompt”.

Rename and organize the controls so that their functions are immediately apparent.

In particular:

- Rename “Transcript” to “Show prompt text”.
- Ensure that “Show prompt text” displays the exact statement and question belonging to the currently active exercise.
- Do not display merely the target word, focus phrase or original published source sentence when the user requests the current prompt text.
- Clearly distinguish the statement from the question.
- Ensure that the displayed text corresponds to the currently selected permutation, including lexical substitutions and distractors.
- Do not reveal the model answer as part of the prompt transcript before the learner responds.
- Allow the displayed text to be hidden again.

Use clear labels for the other assistance controls, distinguishing actions that play audio from actions that reveal written text.

For example:

- Play statement.
- Play question.
- Play focus phrase.
- Play isolated word.
- Show written word.
- Show written phrase.
- Show prompt text.

Retain audio-only learning as the default.

Record written assistance separately from unaided listening performance.

Add regression tests verifying that the displayed transcript corresponds exactly to the currently active exercise and not merely to its associated target vocabulary.

## 3. Review the relevance and purpose of distractors

The product owner encountered the following exercise within a group concerning opening or closing a factory:

“Bratia pracovali spolu. Pracoval každý sám?”

The relationship between this exercise and the surrounding learning material is unclear.

Investigate why this distractor was selected and what pedagogical purpose it serves.

Distractors need not contain the target word. Indeed, their absence of the target word is an important existing requirement.

However, distinguish:

- Targeted distractors designed to defeat an identified guessing strategy.
- Contextually related distractors that assess surrounding vocabulary.
- General unrelated distractors intended to prevent the learner assuming that every exercise concerns the target word.
- Arbitrary filler exercises lacking an identifiable purpose.

Prefer distractors that belong naturally to the same situation or conversational domain where this is compatible with their intended function.

For the factory group, consider questions involving factories, ownership, employees, locations, times, participants or activities, without necessarily containing the target lexical item.

Do not require every unrelated distractor to share the target's subject matter, since that could itself become a predictable clue.

Each distractor must:

- Be linguistically natural.
- Be independently answerable.
- Have a justified correct answer.
- Have an identifiable pedagogical purpose.
- Avoid unnecessary unfamiliar vocabulary.
- Remain indistinguishable from target-bearing exercises during learner presentation.

Record the distractor's purpose in the authoring data, not in the learner-facing interface.

Audit the existing demonstration groups for inappropriate filler exercises.

Update the construction-strategy and failure-mode catalogues where these findings warrant changes.

## 4. Exercise-group progress indication

Provide a persistent and clearly visible progress indicator while the learner works through an exercise group.

The product owner wants to know how many distinct permutations have been encountered and answered correctly before reaching the end of the group.

Distinguish at least:

- Total distinct exercise permutations in the current group.
- Distinct permutations encountered.
- Distinct permutations answered correctly at least once.
- Distinct permutations answered correctly without assistance.
- Remaining permutations.
- Total attempts, including repetitions.

Do not inflate completion counts when the same permutation is repeated.

Use stable exercise and permutation identifiers.

For example, the interface might display:

“Seen: 8/12 — Correct: 6/12 — Unaided: 5/12”

Include a simple visual progress bar or equivalent immediately understandable indicator.

Ensure that progression requirements and completed permutations are not confused.

If adaptive scheduling allows the learner to advance before encountering every permutation, make that distinction clear.

Where appropriate, display aggregate distractor coverage without revealing which current or upcoming exercises are distractors.

Do not disclose information that would allow the learner to predict the status or correct answer of an upcoming exercise.

## 5. Immediate auditory feedback

Add distinct, brief auditory feedback following answer evaluation.

Use:

- A subtle bell or chime for a correct answer.
- A subtle buzzer or other unmistakably different sound for an incorrect answer.

The sounds should be:

- Easily distinguishable.
- Brief.
- Unobtrusive.
- Consistent.
- Suitable for headphone use.
- Quieter than the main speech where appropriate.

Avoid elaborate celebratory effects, harsh alarms and unnecessarily long sounds.

Provide a preference to enable or disable feedback sounds and, if practical, adjust their volume.

Play feedback immediately after the answer has been evaluated.

Do not overlap the feedback sound with Slovak speech in a way that obscures pronunciation.

Do not play feedback sounds before the answer has been submitted.

Distinguish an unknown, ambiguous or unassessable answer from an established incorrect answer. Do not misleadingly play the incorrect-answer sound for an unresolved evaluation.

Prefer local, reusable audio assets or simple procedural sound generation. No external sound service should be required for this feature.

## 6. Prominent visual feedback

The current correctness message is insufficiently noticeable.

Provide an immediately recognizable visual result after submission.

For example:

- A prominent check mark and “Correct”.
- A prominent cross and “Incorrect”.
- A separate indication for uncertain or unassessed responses.

Use appropriate colour, typography and icons, without relying on colour alone.

Keep the following visible until the learner deliberately advances:

- The submitted answer.
- The evaluation result.
- The correct answer.
- Relevant acceptable alternatives.
- The original prompt and associated visual material.

Do not bury the correctness result in a paragraph of explanatory text.

Separate essential immediate feedback from optional pedagogical explanation.

## 7. Prevent layout shifts

When the message “Choose or enter your answer” appears, the current interface shifts vertically, moving controls that the learner may already be attempting to click.

This is unacceptable interaction behaviour.

Ensure that playback-state transitions, response prompts and evaluation messages do not unexpectedly reposition active controls.

Investigate using:

- Reserved space for dynamic status messages.
- Stable answer-control containers.
- Fixed minimum heights where appropriate.
- Updating the contents of an existing element instead of inserting a new element above interactive controls.
- Dedicated persistent feedback regions.

Do not solve the problem merely by shortening the message.

Prevent unexpected layout shifts during:

- Audio playback.
- Completion of prompt playback.
- Beginning of the response interval.
- Appearance of answer instructions.
- Answer submission.
- Display of evaluation feedback.
- Availability of the model answer.

Explicitly test that controls retain their positions while their state changes asynchronously.

Verify this behaviour at the supported viewport sizes.

## 8. Default speaking voice

The product owner prefers the currently available male Slovak voice over Piper Lili.

Select the approved male voice, currently Regulus if available, as the default for new sessions and for users without a previously stored voice preference.

Do not default to Piper Lili when a satisfactory male voice is available.

Preserve explicit user voice selections across sessions.

Where the preferred voice lacks a particular audio asset or delivery mode:

- Report the limitation clearly.
- Generate the missing asset when feasible.
- Do not silently substitute Piper Lili.

Maintain support for multiple interchangeable voices and future balanced randomized voice selection.

## 9. Preserve existing speech requirements

Do not remove or weaken the product owner's previously established requirements:

- Independently synthesized speaking rates rather than digitally slowed recordings.
- Word-separated speech.
- Progressive expansion with small increments between levels.
- Multiple interchangeable voices.
- Independent playback of statements, questions and preparatory expressions.
- Configurable response intervals.

Keep these improvements compatible with the ongoing investigation of higher-quality Slovak speech synthesis.

## 10. Automated and interactive testing

Add regression tests covering:

- Correct transcript selection for the active permutation.
- Correct transcript selection for distractors.
- Transcript display without prematurely revealing the model answer.
- Persistence of submitted answers.
- Distinct permutation accounting.
- Correct accounting when exercises are repeated.
- Separate unaided and assisted completion counts.
- Correct auditory feedback trigger.
- Incorrect auditory feedback trigger.
- Handling of unassessable responses.
- Stable button positions during asynchronous state changes.
- Default male voice selection.
- Persistence of explicit voice preferences.
- Behaviour when preferred audio assets are missing.

Perform an interactive browser test of the complete workflow.

Verify that none of the new features reveals target-bearing or distractor status prematurely.

## 11. Deliverables

Produce:

1. Updated working application.
2. Clear auditory and written assistance controls.
3. Exercise-group progress indicator.
4. Correct and incorrect feedback sounds.
5. Prominent visual answer feedback.
6. Stable interaction layout.
7. Improved distractor selection where necessary.
8. Updated default voice selection.
9. Relevant regression tests.
10. Updated user documentation.
11. A concise report of implemented changes and remaining limitations.

Prioritize practical improvements the product owner can immediately experience.

Do not substitute another extensive theoretical investigation for fixing the reported problems.
