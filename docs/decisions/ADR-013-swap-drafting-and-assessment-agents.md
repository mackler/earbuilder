# ADR-013: Claude Code drafts listening material and Codex assesses it

- Status: accepted
- Date: 2027-01-01
- Related requirements / questions: R-06, Q-06, Q-13, Q-19, Q-21;
  [ADR-011](ADR-011-authoring-and-assessment-agents.md) (superseded by this
  record)
- Decision owner: product owner

## Context

ADR-011 assigned Codex to draft listening sequences and Claude Code to assess
them, specifically so drafting and assessment come from different model
families. During a real `author-slice` run authoring písať's present tense
(1 Jan 2027), Codex's drafts failed the mechanical gate at a high rate: of the
35 meaning/form pairs worked on across the infinitive and the present tense,
25 settled as a gate failure (malformed JSON — a missing required field or an
unexpected key such as `image` or `control.context`), 5 were admitted, 3 were
rejected by review, and none failed from a lack of source sentences. At least
one such failure was directly traced to Codex's own `429 Too Many Requests`
retry exhaustion (tracked separately as issue #16, about the frozen-record
rule not telling a transient provider failure apart from a genuine one, which
applies regardless of which provider drafts). The product owner decided to
keep ADR-011's different-model-families rule but swap which provider holds
which role.

## Options

1. **Keep Codex drafting; fix issue #16 only.** Leaves the high gate-failure
   rate unaddressed if it is not fully explained by rate-limiting.
2. **Transpose the roles: Claude Code drafts, Codex assesses.** Keeps the
   cross-family check of ADR-011; moves drafting to the provider that was not
   producing malformed output in this run.
3. **One provider drafts and assesses.** Rejected for the same reason ADR-011
   rejected it: the judge would be reviewing its own family's output.

## Decision

Option 2. Claude Code (Anthropic), run locally through `claude -p`, now
drafts the listening sequences and their repairs. Codex (OpenAI), run locally
through `codex exec`, now assesses them. Every other rule of ADR-011 is
unchanged: two independent assessments per group, each a fresh session with
no tools and an empty working directory, a first turn that answers blind and
a second turn, resuming the same session, that sees the key and judges; a
group is admitted only if both assessments pass every item and the group;
both providers receive only the word, its forms and tags, the chosen meaning,
the cached source sentences with their provenance, and the drafts, keys and
judgments needed for a repair; prompts stay versioned files under
`builder/prompts/` and are unchanged, since they name no provider.

Later the same day, the product owner asked for this fixed transposition to
be generalized instead: drafting and assessment should be roles, not names,
with the provider filling each role chosen per invocation (a CLI flag on
`author-form`/`author-slice`) or, once built, interactively in a new
authoring web UI — not fixed permanently in code. That generalization is
tracked separately (see Consequences); this record's accepted decision is the
transposition itself and the reason for it, which the generalized mechanism
still needs a default for.

## Consequences

- `builder/drafting.py` calls `agents.claude(...)` where it called
  `agents.codex(...)`.
- `builder/assessment.py` calls `agents.codex(...)` where it called
  `agents.claude(...)`, and needs the same two-turn, same-session flow
  (answer blind, then judge with the key) that assessment already relies on.
  Codex's own resume support (`codex exec resume <session id>`, confirmed in
  codex-cli 0.155.1) is adequate; `builder/agents.py`'s `codex()` and
  `_run_codex()` need session/resume handling added, matching what `claude()`
  already does.
- Every place `builder/README.md` and other documentation describes "Codex
  drafts... Claude Code assesses" needs updating to the transposed roles.
- Tests that assert a specific provider for a specific role (drafting vs.
  assessment) across `builder/tests/` need updating together with the code,
  per the project's test-driven practice.
- Every agent request is still counted and reported per form; replies are
  still cached by content. Model admission stays provisional (ADR-004); the
  owner's listening is the real check.
- This is implementation work, tracked on the GitHub issue tracker for
  Interloq, not carried out directly in this record. The generalization to a
  configurable, per-invocation role/provider assignment (CLI flags now, an
  authoring web UI later) is tracked as its own work and will need its own
  decision record once its design is settled, since it changes how any
  default assignment — including this one — is expressed in the codebase.

## Evidence and review

Decided by the product owner in conversation, 1 Jan 2027, after reviewing the
real gate-failure/admission counts from authoring písať's infinitive and
present tense with the ADR-011 assignment. Revisit after Claude Code has
drafted and Codex has assessed a comparable volume of real material, to see
whether the gate-failure rate actually improves or the problem follows the
task rather than the provider — and also revisit once issue #18 (the actual
root cause found: a prompt that never names the `level` key its own gate
requires) is fixed, since that may remove most of the original motivation for
a fixed transposition.
