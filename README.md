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
| launcher/ | Host-side Bashly launcher for the Earbuilder container (start, shell, run, codex) |

These files started as a specification
baseline. The requirements distinguish the user's expressed goals from
proposed methods; the examples are illustrative, not sourced dictionary
quotations or certified Slovak-language evaluation data.

## Use the experimental application

Open the [clinical listening deck](builder/demo/clinical-deck/index.html), or use the [authoring and learning guide](builder/README.md) to enter a word, inspect its forms, request a proposal and record practice. The local CLI supports independent review and retains rejected revisions. [Milestone results](docs/experiments/experimental-vocabulary-builder-results.md)

For shorter listening practice, [start with an isolated expression and build up to a published sentence](builder/demo/listening-paths/index.html). The progressive player includes aural hints, short groups and optional transcript disclosure.
