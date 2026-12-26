# Can unseen Slovak words yield exercises that require lexical comprehension?

**The frozen rules produced zero families for 36 independently selected lemmas.** A separate sample selected specifically for corpus and semantic-resource coverage produced 20 distinct candidate families from five of six lemmas. Literal substitution worked in many of those cases. Whether either sentence actually licenses the keyed answer remains unresolved. A possession question applied to receiving a *chance* illustrates the gap particularly clearly. Defer a generalized production engine.

## Design and evidence

We tested three hand-designed transformation classes with four binary questions. WordNet noun classes and Wiktionary sense topics nominate animal/plant alternatives. English gloss predicates nominate opposing directions, temporal order and acquisition/relinquishment. Alternatives are discovered from data. The code has no Slovak pair table. The Haskell core takes a typed dimension, opposite poles, source span and two surfaces and returns either a mutation error or a changed sentence and common question with two working answers. Python retrieves candidates, tests the unchanged syntactic environment and records attempts. Exact raw-tag matching is a formal filter. Neither a morphological tag nor a headword's class identifies the sense of a token in context.

The [frozen protocol](../../experiments/lexical/protocol.md) fixes the sampling frame, seed, exclusions, document partition, retrieval budgets and stopping rule. Previous experiment words and the illustrative transfer pair were excluded. Lemmas were drawn before looking up corpus hits or semantic poles. Release familiarity, dictionary editorial selection and coarse gloss predicates limit the resulting inference. No target was replaced. The 36 drawn words include *puto*, *hemofília*, *viesť*, *žuť*, *hynúť*, *driemať* and *koľko*. The quantifier rule found zero eligible entries even though the pronoun draw contained *koľko*. This is an extraction and classification gap. Modal and aspectual competencies had no executable pilot. See the [complete draw and frame sizes](../../experiments/lexical/evidence/sample.json).

Each arm could select two anchor occurrences and two alternatives per anchor. Source-first considered occurrences in corpus order. Contrast-first fixed the class, then favored contexts suitable for person composition, declarative endings and shorter sentences. Both ranked potential alternatives by matching tag availability and seeded rank. This tests a particular retrieval heuristic, not an optimal semantic search. No paid or remote model was used. A structured resource-only proposal was therefore compared with the same proposal after morphology, placement and sentence filters. An AI-versus-rules performance difference is unmeasured.

| Population and arm | Targets with occurrence | Unique published sentences retrieved | Selected anchors | Substitutions attempted | Same tag and literal edit | Families after formal gates | Anchors producing families |
|---|---:|---:|---:|---:|---:|---:|---:|
| Primary, source-first | 15/36 | 271 | 25 | 0 | 0 | 0 | 0/25 |
| Primary, contrast-first | 15/36 | 271 | 0 | 0 | 0 | 0 | undefined |
| Enriched, source-first | 6/6 | 96 | 11 | 18 | 13 | 11 | 8/11 |
| Enriched, contrast-first | 6/6 | 96 | 11 | 18 | 14 | 12 | 9/11 |

The primary draw had six each of pronouns, prepositions, adverbs, adjectives, nouns and verbs. Respectively 4, 3, 1, 2, 2 and 3 had a published occurrence. There were 277 matching tokens and 46 dictionary sense records across the primary draw. None had a supported relation under these rules. All 36 stayed in the unsupported denominator. The enriched sample had 100 matching tokens, 24 dictionary sense records and eight relation records. Counts of **contextually applicable senses are unknown**. Both arms searched the same pools, so their retrieved counts cannot be added. [Arm-level measurements](../../experiments/lexical/evidence/metrics.json) · [Target ledger](../../experiments/lexical/evidence/targets.json)

The diagnostic targets were *klinec*, *zajac*, *nahor*, *neskôr*, *kúpiť* and *dostať*. Their counts of candidate alternative lemmas before sentence checks were 406, 284, 1, 1, 3 and 3. Only *klinec* produced no family. Source-first lost five proposals at surface/tag mapping and two at placement, sentence or class checks. Contrast-first lost four and two respectively. The difference of one producing anchor under matched budgets is insufficient evidence to prefer contrast-first. Formal compatibility rates of 13/18 and 14/18 describe this enriched pool only. The corresponding primary rate has denominator zero. Twenty unique pairs survived across arms, with three shared pairs. Twelve concerned possession, four temporal order, two direction and two category membership. More distinct pairs need not mean more independent frames or target words. [Every attempt](../../experiments/lexical/evidence/attempts.json) · [Generated families, working answers and provenance](../../experiments/lexical/evidence/candidates.json)

## What changed in meaning?

*Dostal novú šancu* fits the broad acquisition gloss. The object is an opportunity. An ownership question presupposes a transferable object and can fail even on the published original. In the noun pilot the corpus describes amulets in the shape of hares. Classifying the referred-to artifacts as animals is questionable. Botanical association also permits plant parts such as *koreň*. In a directional example the surrounding verb describing raising one's gaze gives a clue. A standalone rehabilitation sentence beginning with *neskôr* gives no explicit comparison event. The past form of a possession verb can fit the tag of its replacement while the replacement selects a different argument or clitic. These are author-identified concerns, retained for blind assessment. They illustrate why opposite answer strings in 20/20 pairs are weak evidence for actual answer change.

The substituted variant serves as the target-free distractor. All 20 passed a token-level check across the derived statement, question and keyed answer against the headword and its known inflected spellings. Completeness depends on the morphology inventory. Their adequacy as distractors is unmeasured. The implementation generated one answer per pole. Independently acceptable paraphrase sets and contextual semantic pass counts are unmeasured.

## Shortcut and composition tests

| Probe on 20 distinct pairs | Observed result | Interpretation |
|---|---|---|
| Mask target or replace it with original grammatical features | Identical views for both alternatives in 20/20 | A deterministic solver given only this view can match at most one of two opposite keys per balanced pair. This does not validate either key |
| Other potential words and reduced context | 12/20 had another generated filler. Removing extra clauses changed 11/20 inputs | These probes expose alternatives for review. Clause removal can itself damage a sentence |
| Form and polarity | 6/20 had question/target-or-alternative prefix overlap. 4/20 had asymmetric initial *ne* | Surface cues warrant checking. Neither heuristic proves a defect |
| Frequency versus immediate co-occurrence | Dev unigram guessed original status correctly 12 times, incorrectly twice, abstaining six times. Adjacent lemma counts guessed correctly once and abstained 19 times | Origin may leak a label in repeated practice. These are origin predictions, not semantic answer scores |
| Reference and background assumptions | 9/20 triggered a syntactic or reference warning | Narrow proxies miss implicit world knowledge. Full world-knowledge solver and learner pattern exploitation unmeasured |

Always choosing the first pole gets half the balanced two-variant keys. Showing candidates in generator order would additionally disclose original status. The review pack shuffles and deduplicates prompts. No observed shortcut count is a measured false acceptance. All 20 contextual verdicts remain inconclusive pending review. [Per-pair probes](../../experiments/lexical/evidence/probes.json)

| Competency | Result | Independent evidence |
|---|---|---|
| Morphology only, previous experiment | Eight verb families, 16 variants. Person solver recovered all 16 keys and abstained on all 16 masked items | No independent human labels. This establishes a grammatical route to the answer |
| Lexical only, current experiment | 0/36 primary targets and 5/6 enriched targets generated candidates | 0 independently accepted, 0 independently rejected, 0 reviewed |
| Both dimensions on a published anchor | Zero complete grids under both search budgets | No authentic composition claim |
| Synthetic post-hoc composition control | Four acquired/relinquished × first/second person grids in one authored carrier. Both edit orders reached the same fourth statement in 4/4 | 16 keyed cells. Person alone yields 16/16 role components, leaving two lexical possibilities at each tag. Lemma alone leaves two possible actors. Semantic naturalness and contextual validity unmeasured |

Commutation here describes operations on a single word position. It does not imply semantic commutation where a different verb needs a reflexive marker, different case or changed subject. Score actor and event consequence separately, and permit partial or indeterminate answers. [Prior morphology results](unseen-lemma-results.md) · [Four synthetic controls with component keys](../../experiments/lexical/evidence/synthetic-composition.json)

## Why the earlier test partition yielded no eligible roots

| Successive filter | UD test | UD train |
|---|---:|---:|
| Sentences | 1,061 | 8,483 |
| Finite lexical root | 155 | 1,547 |
| Single finite predicate | 121 | 1,127 |
| Previous target exclusions | 117 | 1,044 |
| Indicative | 115 | 957 |
| Singular | 80 | 729 |
| First or second person | **0** | **265** |

All test sentences have Wikipedia source prefixes. Train includes narrative sources and direct-address contexts. The decisive observed difference occurs at the person gate. This supports a genre explanation without establishing causality or an annotation error. Reproduction counts finite tags on all CoNLL-U rows as in the earlier filter, including empty nodes. The separate lexical trial retained 1,057 test and 6,203 train sentences after excluding development and previous-attempt document stems. The published corpus is a poor proxy for conversational frequency. [Partition and source-prefix audit](../../experiments/lexical/evidence/partition-audit.json)

## Judgment, cost and decision

The blind pack has 42 distinct statement/question prompts, including synthetic controls. The reviewer answers every prompt before seeing any key, then compares related variants, proposes paraphrases and rates the requested gates. No completed independent review was available. Contextual acceptance rate, false acceptance, false rejection and semantic classification accuracy against independent decisions are undefined (zero adjudicated families). No worker or learner was timed. Implementation hours per transformation and review time per accepted family are unmeasured. Local generation took approximately 37 seconds on the recorded run, excluding downloads, compilation, subsequent probes and reviewer time. External service charges were €0. Cost per independently accepted exercise is undefined. [Blind material](../../experiments/lexical/evidence/review-pack.md) · [Replay and review instructions](../../experiments/lexical/README.md)

**Research conclusion.** Reusable rules can nominate contrasting lemma types, acquire source contexts, produce literal substitutions and compose inflections mechanically. The clearest cross-lemma demonstration is acquisition/relinquishment across two enriched targets. None of the tested classes demonstrated contextual lexical comprehension on an independently selected primary target. Words outside these narrow classes, unresolved senses and contexts carrying redundant cues remain unsupported. The fraction unsupported for these rules was 36/36 in the frozen draw. The fraction for Slovak vocabulary generally is unknown. No automatic validator in this trial earned an accuracy claim or a basis for choosing an AI provider. The [relation catalogue and research review](lexical-transformation-catalogue.md) describes further classes and their applicability conditions.

**Proposed exercise-theory and acceptance additions, pending owner approval.** Label each exercise with lexical, morphological or joint competence. For a lexical claim require explicit source sense, contrast sense, common question, changed proposition and evidence that both contexts license different answers. Preserve unchanged-span evidence. Record masking, grammatical-only, frequency and paraphrase challenges alongside contextual judgment. Abstain on unresolved referents or valency. For joint claims require a complete crossed family, independent component scores and a separately recorded published anchor. Keep automated checks, human exercise validation and learner outcome studies as distinct evidence.

**Recommended next step.** Obtain independent Slovak judgments on the frozen packet before changing the rules. Use the resulting failure categories to design a fresh, preregistered test of participant roles, object types and temporal grounding. Keep a broad primary draw alongside any enriched benchmark. The owner still needs to specify acceptable population coverage and false acceptance, whether questions may depend on previous discourse, and how partial joint answers count. A production decision should wait for those judgments and a new held-out result. [Proposed ADR](../decisions/ADR-003-lexical-evidence.md)
