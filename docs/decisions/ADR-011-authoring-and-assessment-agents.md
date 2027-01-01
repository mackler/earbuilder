# ADR-011: Codex drafts listening material and Claude Code assesses it

- Status: superseded by [ADR-013](ADR-013-swap-drafting-and-assessment-agents.md)
- Date: 2026-12-28
- Related requirements / questions: R-06, Q-06, Q-13, Q-19, Q-21;
  [ADR-004](ADR-004-experimental-authoring.md),
  [ADR-008](ADR-008-modified-published-sentences.md),
  [ADR-009](ADR-009-web-sources-for-authoring.md)
- Decision owner: product owner

## Context

Covering every inflected form of a word needs authoring that the owner does
not drive step by step: drafting a listening sequence for each form, repairing
it, and assessing it before it is admitted to practice. ADR-004 left the model
interface as versioned private files with no provider selected, so no agent
could draft or assess material without the owner carrying each file by hand.

## Options

1. **One provider writes and judges.** Simplest to operate, but the drafts and
   their assessments share one model's blind spots, and the judge is
   reviewing its own family's output.
2. **Codex writes and Claude Code judges.** Two providers the owner already
   uses under existing plans; drafting and assessment come from different
   model families. Two assessments still share one family.
3. **Human review only.** The strongest check, but it leaves the owner to
   review every group of every form before practice, which defeats the aim of
   covering a whole paradigm without driving each step.

## Decision

Option 2.

- Codex (OpenAI), run locally through `codex exec`, writes the listening
  sequences and their repairs.
- Claude Code (Anthropic), run locally through `claude -p`, assesses them.
  Both run under the owner's existing accounts; the application stores no API
  key.
- Each exercise group needs two independent assessments. Each assessment is
  its own fresh Claude Code session with no tools and an empty working
  directory.
- Each session first answers the group's questions without the key. Those
  answers are checkpointed in the store. In a second turn of the same session
  it sees the key and judges the group.
- A group is admitted only if both assessments pass every item and the group.
- The two providers receive only:
  - the word, its forms and morphological tags;
  - the chosen meaning;
  - the cached source sentences with their provenance;
  - the drafts, keys and judgments needed for a repair.
- No other external service receives anything, apart from the ADR-009 sites,
  which receive the word and search patterns.
- Prompts are versioned files under `builder/prompts/`.

## Consequences

- Every agent request is counted and reported per form.
- Replies are cached by content, so re-running costs no new requests.
- Both assessments come from the same provider family, so their errors may be
  correlated.
- Model admission stays provisional (ADR-004), and the owner's listening is
  the real check.
- Codex's read-only sandbox can still read the filesystem. Its working
  directory is empty and the prompt limits it to the supplied data, but this
  is an operational limit, not an enforced one.

## Evidence and review

The owner's answers Q2 and Q4 in the refinement of the issue "Produce learning
material for every form of one new word" (28 Dec 2026). The number ADR-010 was
proposed for this record there, but had meanwhile been taken by the media
toolchain decision. Revisit after the owner has listened to the first authored
word.
