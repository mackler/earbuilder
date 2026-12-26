# Autonomous generation for unseen target lemmas

**The system produced eight previously untargeted verb families using a single grammatical rule. All sixteen answers were recovered by a separate text-only morphological solver. Independently established pedagogical validity remains open.**

| Partition (UD Slovak-SNK r2.15) | Sentences scanned | Single-finite-verb roots meeting initial person/lemma criteria | Distinct candidate families | Mechanically verified | Independently human-reviewed |
|---|---:|---:|---:|---:|---:|
| test | 1,061 | 0 | 0 | 0 | 0 |
| train, previously unused in this project | 8,483 | 265 | 8 | 8 | 0 |

The rule was written before reading the new sentences. When the designated test split yielded no candidates, the protocol was extended to a second source partition before fetching it. The grammatical rule and selection limits remained fixed. The pipeline selected lemmas in corpus order, queried the morphology table for a counterpart with the same features except person, and substituted exactly the selected token. Question and answer templates were shared across all lemmas. Neither a developer nor a model supplied per-word substitutions. The word “unseen” describes target selection in this project, including exclusion of thirteen previous targets. It makes no claim about familiarity to Slovak speakers or overlap with an external model's training set.

The eight lemmas were vyhrávať, pamätať, ostať, začínať, ručiť, priznať, želať and podávať. Of 265 candidate roots, 159 failed the contextual filter, 27 lacked the precise source analysis in the morphology dump, one had an incompatible tag, one lacked a unique counterpart, and 69 were duplicate lemmas or beyond the eight-family cap. Eight families remained. The eight-family cap makes 8/265 unsuitable as an estimate of general pedagogical yield.

## Validation evidence

A separate verifier reopened the published sources and checked each occurrence, fixed wording, dictionary membership, isolated feature change and corresponding answer change. A second program received opaque identifiers and the statement/question only. Its mechanism looks up possible finite-verb person values across all words in the statement and abstains on ambiguity. It recovered the intended role on **16/16** variants. It abstained on **16/16** masked variants. The solver shares the morphological dictionary with the generator. These results measure recoverability of the grammatical information and do not establish naturalness, freedom from contextual shortcuts or mastery of a lexical sense.

For **2/8** families the derived spelling also appeared as the same lemma and grammatical tag in another UD sentence of the evaluated partition. For the other six, the counterpart has dictionary evidence; its authentic occurrence elsewhere was not established in this run. Source anchors are authenticated regardless of counterpart attestation.

All eight original anchors used first person. Revealing original/derived status would allow the learner to answer every item by its label. Hide those labels, shuffle the stimuli and assess original-second-person families in another sample before claiming balance. Formulaic utterances can suggest a speaker even after masking; the lexical solver cannot test that shortcut. The same-lemma substitutions supply grammatical alternatives. This pilot includes no lexical-sense discrimination or lemma-free distractor pack.

## Independent-review disposition

No independent Slovak reviewer supplied judgments. There are **zero independently accepted families, zero independently rejected families, and eight pending**. The acceptance rate among reviewed families is undefined. The blind packet omits target, provenance, verdict and answer. The review tool records all initial answers before any answer key is revealed. It then requests nine per-variant judgments. Both variants must clear all gates for a text pass. Reviewer independence is self-attested; separate listening review would be needed for audio quality.

[Blind reviewer packet](../../experiments/unseen/run/train/blind.json) · [Audit results with answers](../../experiments/unseen/run/train/results.json) · [Frozen protocol](../../experiments/unseen/protocol.md) · [CLI and review instructions](../../experiments/unseen/README.md)

The full CLI replay reproduced both attempt and exercise ledgers and the scored results byte-for-byte. Its first implementation included the output-directory name in blind IDs. The verifier now uses the pinned corpus partition for stable IDs. The person-rule tests and blind-review ordering tests passed.
