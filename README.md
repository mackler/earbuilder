# Slovak Vocabulary Builder

An oral/aural vocabulary learning tool for a learner of Slovak. Given a word,
the intended product generates exercises across its inflected forms, based on
published Slovak usage, with contrastive distractors and a pause for speaking
before a spoken model answer. Each exercise is eventually delivered as an MP3.

The principal challenge is not audio synthesis: it is making the correct
answer depend on understanding the target word or form, rather than on guessing,
word matching or redundant contextual clues.

## Start here

| File | Purpose |
| --- | --- |
| AGENTS.md | Standing instructions for Codex and other repository agents |
| docs/requirements.md | Product requirements and boundaries |
| docs/exercise-theory.md | Proposed contrastive exercise methodology |
| docs/acceptance-criteria.md | Exercise and system quality gates |
| docs/open-questions.md | Decisions requiring investigation or owner input |
| docs/decisions/ | Decision records, including template |
| examples/ | Synthetic positive/negative evaluation fixtures |
| PLANS.md | Proposed phased development plan |

These files are an initial, unapproved-for-implementation specification
baseline. The requirements distinguish the user's expressed goals from
proposed methods; the examples are illustrative, not sourced dictionary
quotations or certified Slovak-language evaluation data.

## Start a Codex session

Extract this directory, initialize a Git repository if desired, and start Codex
from its root. Review and commit the documents as the initial baseline. A
suggested first prompt:

> Read AGENTS.md, all four specification documents, PLANS.md, the decision
> records, and the example corpus. Act as a requirements analyst, not an
> implementer. Identify ambiguities, contradictions, missing requirements,
> invalid assumptions and foreseeable failure modes. Ask me prioritized,
> specific questions with alternatives, consequences and a recommendation.
> Propose a small first validation experiment and its acceptance criteria.
> Do not modify files or implement the application until I approve the scope.

No application, audio files, credentials, or external corpus data are included.
