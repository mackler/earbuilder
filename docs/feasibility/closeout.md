# Feasibility disposition

**Technical assembly is feasible on one GNU/Linux machine. Exhaustive, independently validated conversational coverage remains unresolved.** The decision is to defer production implementation. A local Haskell core, a local morphology index, traceable corpus occurrences, SQLite checkpoints and a replaceable offline speech executable are the strongest candidates for an owner-approved slice. Python with the same contracts is a practical alternative. Selecting a generation provider or promising exhaustive coverage would exceed the evidence.

## Final experiments

The additional coverage experiment uses the fixed eleven-lemma list, every distinct surface associated with each lemma in the 2015 morphology dump, and every token of the r2.15 UD development split. It asks whether fetching the whole lexicon solves sentence acquisition. Of 153 lemma–surface pairs, 24 occurred at least once. For ruka, two of nine surfaces occurred. For pekný, zero of 37 occurred. All 129 missing pairs are individually listed. Different senses or grammatical analyses sharing a spelling count once within a lemma. A hit may have the wrong sense or register. The reference population is the selected dictionary and split, so these proportions cannot estimate coverage in Slovak generally. [Cell ledger](../../experiments/feasibility/surface-coverage.tsv)

A second experiment reconstructs the spatial family from the pinned treebank checksum, sentence ID, token and exact character span. It emits two S/Q/A records with the original source and substitution, form features, origin and review state. The comparative question requests the upper object. The intended answer changes from the cover to the dust. The candidate remains under review because register, background plausibility, binary guessing and source attribution all matter. A renderer's technical success on a separate synthetic fixture does not promote this sourced candidate. [Family replay](../../experiments/feasibility/trace_family.py)

The morphology-assisted development probe checks whether the observed noun case is licensed by the preceding preposition in I-04. A nonempty intersection is necessary for this controlled construction, but cannot establish the intended sense. This narrowly scoped rule uses the actual dictionary and never saw held-out judgments. Compare its output with the original structural signals, which missed I-04. [Dictionary case probe](../../experiments/feasibility/government.py) · [Observed outcomes](../../experiments/feasibility/government.txt)

## A–H decision ledger

| Experiment | Outcome | Remaining evidence and how to obtain it |
|---|---|---|
| A · Morphology | Diagnostic forms and a limited feature mapping demonstrated. Source tags can outnumber distinct sounds. | Approve sense- and construction-specific inventories, then adjudicate missing, defective, syncretic and analytic cells independently. |
| B · Authentic examples | Published local occurrences recovered with exact locators. Attached dictionary examples supplied zero of the eleven requested spellings. | An authorized conversational corpus or dictionary edition and review of verbatim sentences and permissible derivatives. |
| C · Mutation | Six strict substitutions, one plausible answer-changing contrast in two intentionally selected anchors. | Blind review with a representative denominator including failed anchor searches. |
| D · Generation | Placement-specific trials and a reproducible source-to-pair transformation. | No model/provider benchmark or exhaustive generation yield. Compare versioned candidate generators on identical, authorized inputs. |
| E · Adversarial validation | Development signals, a narrow morphology check and five reserved evaluation families. | Independently adjudicate acceptable responses and per-gate labels. Report counts and abstentions separately for valid and invalid families before tuning on new families. |
| F · Speech | Offline neural inference, local baseline, pause insertion and MP3 round-trip demonstrated. | The session's audio input returned “audio content omitted because you do not support audio input.” A Slovak listener must still assess the files. No perceptual score was imputed from file metadata. |
| G · Integration | Four languages consumed local data. Haskell also handled local tools, timeout and valid/malformed loopback responses. | No approved live hosted inference integration. A cache search yielded recognition/layout models, with no usable local Slovak instruction model identified. A live provider trial needs a named approved service or local model and eligible inputs. |
| H · Costs | Source scan, storage and audio costs measured locally. Candidate/acceptance and paradigm cost equations documented. | No independently accepted family, measured provider token cost or reviewer labor. Record elapsed review minutes, all attempts, tokens and accepted count in the next reviewed batch. |

## Review procedure and stopping condition

For audio use the three files below in shuffled order. A listener should transcribe S and Q without the transcript, answer during the pause, then hear the model answer. Record misunderstood words, short/long vowel errors, stress, contour, pace, answer onset and unintended emphasis. Record each judgment by sample, device and listener. Sample C is the neural output saved from the verified temporary render. All three use the same synthetic item. Vary text and speakers in a subsequent evaluation.

For text, give a Slovak reviewer only the statements and questions first. Record acceptable answers, then reveal the candidate answer. Request pass/fail/uncertain for each relevant gate, with reason and competence. Mask the target, compare variants and identify clues. Freeze the family split before revealing verdicts to validator developers. Resolve disagreements by recording both readings and an adjudicated outcome. Review time and unresolved labels contribute to the cost ledger. No person was designated and no ratings were received. Separate evidence from learners on fresh contexts is required to assess actual comprehension.

[Listening sample A](../../experiments/feasibility/listen-A.mp3) · [Listening sample B](../../experiments/feasibility/listen-B.mp3) · [Listening sample C](../../experiments/feasibility/listen-C.mp3) · [Held-out families](../../experiments/feasibility/heldout.tsv)

The remaining owner decisions concern the inventory and exception policy, permitted sources and external processing, promotion thresholds, review assignment, voice and pause suitability, and whether the demonstrated yield warrants a production slice. Both ADRs remain proposed. [Local core](../decisions/ADR-001-local-core.md) · [Source and validation](../decisions/ADR-002-source-validation.md)
