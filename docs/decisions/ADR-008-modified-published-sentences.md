# ADR-008: Modify the closest published sentence when none carries the target

- Status: accepted
- Date: 2026-12-27
- Related requirements / questions: R-06, R-07; Q-04, Q-14
- Decision owner: product owner

## Context

R-06 requires a target-bearing sentence from a published Slovak source. For
many inflected forms and senses no published full sentence containing the
exact target form has been found; the word-centred milestone records such
forms (for example *otvoríme*) only as requests. Q-04 asked whether a full
published sentence is required, and Q-14 what happens when none is available.

## Options

1. Defer the form until a published sentence is found. Keeps authenticity but
   leaves much of the paradigm without material.
2. Use a generated sentence marked as generated. Covers every form but loses
   the natural complexity the owner wants from published Slovak.
3. Modify the closest similar published sentence. Keeps as much published
   wording and construction as possible while covering the form.

## Decision

A published full sentence containing the target form in the intended sense is
preferred. If none can be found, the closest similar published sentence must
be modified to carry it.

The modification changes as little as practicable, keeps the original
grammatical construction and natural complexity, and must produce grammatical,
natural Slovak in the intended sense. The original sentence, its source
locator and each edit are retained, and the result is never described as a
quotation.

The order of closeness, most preferred first:

1. The same lemma and sense in another inflected form, changing the form and
   only the words that must agree with it (for example *otvorili* →
   *otvoríme* with its subject).
2. A published sentence that instantiates a dictionary phrase, collocation or
   construction for the sense, with the target form substituted into it.
3. A published sentence using a comparable word in the same construction,
   with the target substituted (the strict substitution of R-07).

## Consequences

- Deferral applies only when no sufficiently close sentence exists, and the
  coverage inventory then reports the gap explicitly.
- Provenance distinguishes verbatim, question-transformed and modified
  sentences; coverage reports which forms rest on modified sentences.
- A modified sentence needs an independent naturalness and sense review like
  any other new material; model approval stays provisional.
- The search for an unmodified sentence should be repeatable, so that a later
  find can replace a modified one.

## Evidence and review

The owner's instruction and confirmation of the order of closeness, in
conversation on 27 Dec 2026. Revisit the order after the first words are
authored under it, using the owner's listening feedback.
