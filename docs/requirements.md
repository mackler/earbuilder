# Product requirements

Status: initial specification; expressed requirements are authoritative subject
to owner correction. Proposed refinements require approval. See
[open questions](open-questions.md).

## Purpose

Help the owner increase understanding and active oral vocabulary in Slovak.
The learner chooses a new word when encountered. The primary exercises are
listening and speaking, not reading, translation, or written quizzes.

## Expressed requirements

| ID | Requirement |
| --- | --- |
| R-01 | Accept a Slovak word chosen by the learner. |
| R-02 | Exemplify all applicable inflected forms: verbs across person, number, tense, mood, voice, etc.; nouns across case and number; other parts of speech according to their grammatical properties. |
| R-03 | Emphasize recognizing forms embedded in complex, natural conversational sentences. |
| R-04 | Each exercise contains three spoken sentences in order: statement, question, answer. Insert silence between question and answer long enough for the learner to answer aloud. |
| R-05 | The target form may occur in the statement, question, answer, multiple sentences, or no sentence. |
| R-06 | At least one target-bearing sentence used as an authentic exercise exemplar must come from a published Slovak-language source; prefer dictionary examples. A source-derived question qualifies when it preserves the exact target form, sense, grammatical interpretation and relevant construction. Keep the original and identify edits. If no published sentence carries the target form in the intended sense, minimally modify the closest similar published sentence instead ([ADR-008](decisions/ADR-008-modified-published-sentences.md)). |
| R-07 | Generate mutations by replacing the target word in the established statement or question (after any interrogative derivation) with another word, preserving the remainder of that sentence; adjust the other two sentences so the answer is correct for the new statement and question. |
| R-08 | Include distractor exercises that do not contain the target word so the learner cannot assume it is always present. |
| R-09 | Design questions such that correct answers demonstrate understanding and hearing or speaking the target. Prevent reliable shortcuts, particularly lexical matching, redundant cues, and predictable distractors. |
| R-10 | Generate one MP3 sound file per exercise for each target form, using an AI Slovak voice. Written text may be supplied for clarification, but must not be needed to complete the exercise. |

R-08 reduces guessing strategies but cannot eliminate all chance success.
No individual response proves knowledge conclusively. The aim is diagnostic
evidence across varied exercises, not a mathematical guarantee about a learner.

## Proposed operational refinements

These refine the requirements without silently narrowing the intended scope:

- Normalize input to a lemma, part of speech, sense and morphological analysis.
  Preserve ambiguity, irregularities, multiword forms and syncretism. Treat
  unattested/impossible feature combinations as not applicable, not missing.
  Do not invent forms merely to complete a Cartesian product.
- Organize exercises into contrastive families: authentic seed, target-bearing
  derivatives, target-free mutations, questions and answers, provenance and
  coverage metadata. An untouched seed remains distinct from a generated
  mutation even when both appear in the same family.
- Represent receptive (target heard in statement/question) and productive
  (target in expected spoken answer, not heard beforehand) evidence separately.
  Other placement patterns remain available; record what they can assess.
- For listening tests, prefer open prompts and neutral paraphrases that require
  the meaning of the target. For speaking tests, accept the distinction between
  a semantically correct paraphrase and actual production of the target form.
- Maintain a coverage report by lemma, lexical sense, morphosyntactic form,
  placement and contextual variation. Report unsatisfied coverage explicitly.
- Shuffle/interleave exercises and avoid predictable ordering, target frequency,
  answer position, wording, or prosodic cues. Record evaluation/train splits
  if using a held-out assessment set.

## Source policy (proposed)

Keep exact source text, publication/dictionary title and edition where known,
entry or passage locator, stable URL or bibliographic reference, retrieval
date if applicable, and attribution/reuse conditions. Distinguish a sentence
from a dictionary phrase or generated expansion. A generated expansion cannot
be described as verbatim authentic text. Source discovery and licensing are
separate from pedagogical validity. Do not redistribute complete protected
corpora or invent sources. The Slovak Academy of Sciences dictionary portal
(https://slovnik.juls.savba.sk/) is a candidate for investigation; no source
access method or redistribution permission is assumed.

## Deliverables and scope

The eventual minimum user-visible outcome is a set of playable Slovak MP3
exercises plus enough metadata to identify the target, form, family and
source. The internal data must allow auditing how each exercise was made and
validated. Pause duration, filenames and packaging are open decisions.

A GUI, speech recognition, automatic grading, spaced repetition, learner
accounts, cloud deployment and multi-language support are not established
requirements. They may be considered separately. These documents do not
choose implementation language, database, model, provider, platform or budget.
