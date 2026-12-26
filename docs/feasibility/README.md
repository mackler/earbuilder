# Feasibility study · 2026-12-25

**Recommend a local Haskell core for a future approved slice, with source, inference and audio tools behind process boundaries. Defer production selection until a reviewed family clears the source, linguistic and listening gates.** Source availability and pedagogical yield pose greater demonstrated risks than language interoperability.

| Question | Evidence and decision consequence |
|---|---|
| Can the sources supply target forms and examples? | The morphological database returned all 11 requested spellings. Only six had exact lemma/form occurrences in the UD development split. A form, a sense and a usable conversational context require separate evidence. [Source evaluation](sources.md) · [Linguistic experiments](results.md) |
| Does strict substitution work? | Six substitutions preserved the literal remainder. One provisionally changed the supported semantic answer while retaining grammaticality. Two selected anchors are too few to estimate general yield. [Contrasts and validation](results.md) |
| Can the stack stay small? | All four candidate languages read Slovak data. Haskell invoked local tools and handled schema failure over loopback. A separate Python application service has no demonstrated need. [Engineering, architecture and cost](engineering.md) |
| Is audio delivery feasible? | Local synthesis and MP3 verification worked for two speeds. Independent judgments on register, pronunciation and prosody remain necessary. [Offline dictionary and voice](offline.md) |
| Can we measure learning or automate promotion? | Five of 13 development families triggered simple signals. Independent labels and learner responses are absent. No defensible estimate of validator accuracy or mastery. [Method and review packet](../../experiments/feasibility/README.md) |

R-01–10 are expressed requirements. Existing AC/FC gates and the theory are provisional operational guidance. Zero-spend pilots, 11 diagnostic spellings and three seconds of silence are experimental choices. Research authorization covers this study only.

## Risks and owner decisions

| Risk / open question | Impact | Evidence or decision needed |
|---|---|---|
| Research-only or edition-specific rights | Retrieved anchors may be ineligible for audio or external inference | Confirm publication, adaptation, redistribution and processing terms separately. |
| Syncretism, analytic forms, homonyms and lexicalized senses | False completeness | Approve a finite inventory, multiword policy and treatment of impossible cells. |
| Agreement repair or sense shift | Inflated mutation yield | Keep strict outcomes visible. Owner decides whether repairs ever qualify. |
| Shortcut solving or rejecting valid paraphrases | Misleading assessment | Separate semantic answer, form production and grammar. Decide control exclusion and thresholds after blind review. |
| Source availability and register | Written citation may make a poor oral prompt | Specify unit of authenticity, desired register and missing-example policy. |
| Model drift, biased evaluation and cost | Unreproducible judgments or repeated waste | Approve any external provider, budget, corpus transfer, retry limits and review routing first. |
| Prosodic cues or insufficient pause | Technically valid MP3 can reveal or truncate an answer | Independent blind listening, learner pace and pause decision. |
| Missing independent review | Unknown false acceptance, rejection and naturalness | Reviewer supplies held-out gate labels and listening judgments before promotion. |

The alternative is a Python local monolith with the same contracts if NLP experimentation outweighs static modeling. Rust and Scala remain viable. Keep provider and database selection provisional. The experiments are isolated from production and existing requirements. See the proposed ADRs and the repository's open questions before implementation.

[Final disposition, additional experiments, listening files and unresolved evidence](closeout.md)
