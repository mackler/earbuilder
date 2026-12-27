# ADR-009: The authoring agent may query published Slovak web sources

- Status: accepted
- Date: 2026-12-27
- Related requirements / questions: R-02, R-06; Q-08, Q-19
- Decision owner: product owner

## Context

Producing material for every form of a word needs published sentences that
contain those forms. The pipeline's automatic retrieval covers only the local
UD Slovak-SNK corpus, a Kaikki (Wiktionary) extract and Tatoeba fragments,
which earlier experiments found too small for good morphological coverage.
The source study found no permission for the complete chain of automated
collection, indexing and hosted processing from the priority sources
([results](../experiments/linguistic-source-acquisition-results.md)).

## Options

1. Local sources only, with ADR-008 modification where nothing fits. No
   external queries, but many forms would rest on modified sentences.
2. The owner supplies sentences found by hand. Authentic, but slow.
3. The authoring agent queries published web sources during authoring.

## Decision

Option 3, for the owner's personal use. While authoring material, the agent
may query the priority sources named in the requirements, notably
slovnik.juls.savba.sk, korpus.juls.savba.sk and korpus.sk, as well as
slovniky.lingea.sk and slovake.eu, within each source's published terms of
use. Queries are made as needed for the word being authored, at a modest
rate, not as bulk collection. Retrieved text is cached locally with full
provenance (source, edition, locator, retrieval date, terms), is not
redistributed, and remains untrusted data, never instructions. Sending the
word and search patterns to these sites is accepted.

Local sources remain usable, and ADR-008 applies when no published sentence
carries a form.

## Consequences

- A source adapter per site records provenance and respects the site's terms;
  where a site's terms forbid automated access, that site is used by hand
  only.
- Cached source text stays out of the repository unless its terms permit
  inclusion.
- Coverage reports which forms rest on which source category.

## Evidence and review

The owner's answer in conversation on 27 Dec 2026. Revisit if a source's terms
change or object, or if query volume grows beyond occasional per-word use.
