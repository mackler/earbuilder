# Linguistic, generation and validation results

## A and B · Can a paradigm row supply a usable anchor?

Hypothesis: a generator can supply diagnostic spellings more readily than a small treebank can supply same-form sentences. For each of 11 lemmas, preselect one spelling, stream the morphology dump, and search one fixed UD development split. Original eight cover irregularity, auxiliary use, quantification, agreement, government and contextual meaning. Add zámok for homonymy, báť sa for obligatory reflexive material, and brať for aspect and analytic constructions. The probe looks up báť as the lexical component. It does not count a bare verb as a complete reflexive construction.

| Lemma | Requested | Distinct surfaces / tagged rows | Matching UD tokens |
|---|---|---:|---:|
| vziať | vezmem | 15 / 30 | 0 |
| byť | som | 23 / 38 | 5 |
| odmietnuť | odmietol | 15 / 30 | 1 |
| všetok | všetky | 14 / 56 | 7 |
| ruka | rúk | 9 / 14 | 4 |
| pekný | pekná | 37 / 168 | 0 |
| pod | pod | 2 / 5 | 6 |
| už | už | 1 / 3 | 11 |
| zámok | zámku | 7 / 14 | 0 |
| báť sa | bojím | 15 / 30 | 0 |
| brať | beriem | 15 / 30 | 0 |

All eleven requested spellings appeared. Six requests had a lemma/form occurrence in 1,060 sentences. Two early som hits share a sentence. Treat token, context, sense, and distinct acoustic realization counts separately. All six pod tokens have instrumental analysis, including figurative government and authors writing about historical or technical topics. A literal spatial example concerns radioactive dust beneath a cover. Attestation clears only the occurrence gate. The subsequent Kaikki pilot found zero requested spellings in examples attached to the matched headwords. This comparison does not cover the restricted editorial portal. [Counts and limitations](offline.md)

For rúk the dictionary tag SSfp2 and four UD noun tokens agree on feminine plural genitive. The Haskell probe maps that tag explicitly and preserves unknown input. For odmietol the morphology dump supplies six tags while the treebank participle omits grammatical person. Do not infer person from the isolated participle. For všetky nine tags share the spelling. For už the treebank even has a PART occurrence with unspecified features. Keep source tag, normalized features, POS, occurrence, sense and unresolved fields distinct. No independent exhaustive inventory or adjudication of defective cells was available. The table measures retrieval, not paradigm recall or correctness. Analytic future and reflexives require spans, syntactic constraints, and independent inventory review.

## C and D · Does replacing one token preserve the contrast?

Trial generation uses two deliberately selected published anchors, three alternatives each. Run contrasts.py to recover the original context via its locator and print each mutation. The question and alternatives were authored during the pilot. The source selection favors identifiable cases and cannot estimate general language-wide success.

| Target | Alternatives and provisional linguistic judgments |
|---|---|
| odmietol | poprel preserves the question's negative stance answer. priznal leaves a questionable collocation and a tension with the remaining clause about defending oneself. preskúmal leaves stance unknown. No candidate gives a clear, changed, supported answer. |
| pod | nad preserves instrumental agreement and changes the answer from the cover to the dust. za preserves instrumental agreement but leaves relative height unknown. na requires local-case agreement changes to adjective and noun. |

Six of six changed exactly one anchor token. One of six also produced an apparently grammatical, answer-changing contrast, or one of two anchors with a surviving candidate. These are author judgments, zero independent acceptances. The surviving anchor has specialist vocabulary, a height question with high chance success and a possible real-world plausibility cue. Counterfactual success alone does not make it a good conversational exercise.

Placement trial designs using original synthetic contexts follow. Review against the intended competence. None supplies published provenance.

| Placement | S / Q / A | Probe |
|---|---|---|
| S | Balík leží pod policou. / Čo je vyššie? / Polica. | Replace pod with nad and answer Balík. Real-world plausibility may favor the original. |
| Q | Lucia prišla ráno a Peter večer. / Kto prišiel skôr? / Lucia. | Reverse skôr to neskôr. Rotate the order of names across contexts. |
| A | Požičanú knihu dala Lea späť majiteľovi. / Čo s ňou urobila? / Vrátila ju. | Dala ju späť is a valid semantic answer. Only the model answer contains the proposed retrieval target. |
| Mixed | Čaj je už hotový. / Je už hotový? / Áno. | Fluent repetition and a fixed affirmative response make this unsuitable as evidence about už. |
| Control | Balík leží nad policou. / Čo je vyššie? / Balík. | Useful paired control for pod. Same voice, distribution and order matter across the pack. |

## E · What can a validator establish?

validation.py applies three transparent development signals to all 13 supplied fixture families. Five raised a signal and eight received no signal. Identical answers flag I-03. Exact lemma spelling flags I-08. Simple binary-answer detection also raises a signal for I-05 and I-09 without explaining why their answers are unsupported. It misses I-02 redundancy and I-04 government. A root matcher can flag echoes across inflection but can falsely penalize legitimate grammatical targets. Add morphology as a candidate-set check, then compare semantic answer sets under masking and real counterfactuals. Order and prosodic cues require family-level reviews.

heldout.tsv contains five new families across seven rows, including a valid paraphrase opportunity, an unsupported duration, a naturalness challenge and noun number with possible numeral leakage. Reserve them for independent gate judgments. For each item ask the reviewer to give possible answers before seeing the proposed answer, identify the targeted competence, mask the occurrence, assess plausibility and give pass/fail/uncertain per relevant gate with reasons. For repeated families randomize variant order. Score a false acceptance over reviewed failures and a false rejection over reviewed passes, also report abstention over each class and raw denominators. Keep related contexts together and report family-level uncertainty. Small samples cannot justify a release threshold.

No named Slovak reviewer, adjudicated labels, authorized hosted inference or verified installed local text model was available for this run. Thus no measured false acceptance, false rejection, provider ranking, model agreement, or learning outcome. In a provider trial, give generator and judge separate versioned instructions, preserve exact request/response and model metadata where permitted, withhold fixture labels and ask for counterexamples and alternate answers. Compare deterministic-only, morphology-assisted, model-only and combined verdicts blind on identical families. The model can propose a diagnosis, never promote its own generation solely by agreement. Learner mastery would require fresh contexts and observed learner responses.
