# Open questions

Status: unresolved unless linked to an accepted decision. Ask prioritized,
bounded questions; do not turn assumptions into requirements.

## P0 — resolve before the first implementation slice

| ID | Question | Trade-off / suggested starting point |
| --- | --- | --- |
| Q-01 | What does a correct spoken answer mean: semantic equivalence, exact target production, grammatical correctness, or several separate scores? | Separate receptive correctness from target retrieval; an equally correct paraphrase cannot be counted as evidence of that target's production. |
| Q-02 | Must every target exercise admit a literal single-word mutation, or may minimal agreement/case repairs and multiword token replacement occur? | Strict substitution maximizes experimental control but may exclude parts of the paradigm. Preserve strict cases and explicitly flag repairs pending approval. |
| Q-03 | Is distractor absence defined by exact surface form, lemma, derivational family or shared root? | Lemma-wide exclusion is a conservative provisional default; related roots may still leak clues. |
| Q-04 | Is an authentic published *full sentence* required for each variant, each target-form family, or each exercise? What happens when only a dictionary phrase exists? | Exact seeds and synthetic mutations need distinct provenance; do not falsely label a phrase expansion as a quotation. |
| Q-05 | What is the standard of proof for target necessity? | No absolute guarantee; use counterfactuals, adversarial tests, review, and empirical chance/shortcut performance across families. |
| Q-06 | Who validates Slovak naturalness, meanings and inflections, and what is promotion policy for uncertain exercises? | Model judges are scalable but fallible; independent human-reviewed evaluation is desirable. |
| Q-07 | How should lexical senses, aspect partners, homonyms, syncretism, periphrastic forms and impossible combinations count toward exhaustive coverage? | Define a finite paradigm per lemma/sense before asserting completeness. |

## P1 — resolve before generation and source ingestion

- Q-08: Approved source dictionaries/corpora? Access mechanism, reuse terms,
  licensing, citation granularity, treatment of historical/literary examples?
- Q-09: What level of conversational complexity, vocabulary difficulty and
  register? Should the system avoid unknown non-target vocabulary or allow
  multiple new words?
- Q-10: How many independent contexts, contrasts, distractors and each placement
  per form/sense? Which patterns are required versus optional?
- Q-11: Are yes/no questions acceptable? What mix with open-ended questions?
  How should absence of a target be made unpredictable across practice?
- Q-12: How should input handle an already-inflected word, ambiguous spelling,
  variants, idioms or multiword expressions? Ask user or offer analyses?
- Q-13: What evaluation corpus size, independent review process, thresholds
  for false acceptance/rejection, and cost/latency budgets are acceptable?
- Q-14: When a natural authentic example is unavailable, should the form be
  deferred, use a generated exemplar marked as such, or request review?

## P2 — resolve before audio/delivery

- Q-15: Desired pause duration: fixed, estimated by expected answer length,
  user-configurable, or some combination? Any pause between S and Q?
- Q-16: Slovak voice(s), speaking speed and register; varied voices or same
  voice? How verify pronunciation, stress, vowel length and prosody?
- Q-17: MP3 naming, directory structure, metadata, playback order and whether
  to export playlists/transcripts/source notes separately?
- Q-18: Is the scope simply offline MP3 files for self-assessment, or should
  recordings, automatic speech recognition, scoring and scheduling be added?
- Q-19: Local/remote usage, approved APIs, privacy, service cost, offline
  operation and corpus storage requirements?

## Architecture decisions (not yet made)

- Q-20: Implementation language (Haskell preferred by owner, but assess
  available libraries and integration practicality), schema/data storage,
  application interface, deployment and dependency choices.
- Q-21: How to isolate models/providers and deterministic transformations;
  how to version model prompts, cache outputs and reproduce evaluations.
