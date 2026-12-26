# Experimental Slovak exercise pipeline

**Result.** The local CLI carried three target requests through morphology lookup, published-source retrieval, candidate selection, mutation, validation and review audio generation. Two published spatial families survived the authored checks. No independent reviewer has accepted an exercise. The experiment supports technical integration and exposes evidence gaps in systematic exercise production.

## Comparison and interpretation

Both methods requested one form per lemma in the same 1,060-sentence UD split. The requested spellings all occur in the morphology inventory. Corpus retrieval yielded six tokens of pod, one of odmietol and zero of vezmem. Three requested cells thus have morphology coverage and two have a published occurrence. Across methods these are seven unique occurrences, never fourteen independent observations. Each strategy could select two anchors per form and try two substitutions per anchor.

| Development measure | Source-first | Contrast-first |
|---|---:|---:|
| Examined source sentences over the three requests | 3 | 3 |
| Strict token substitutions | 4 | 6 |
| Sentences yielding provisional families / selected | 0/3 (0%) | 2/3 (67%) |
| Template-supported answer changes / attempted substitutions | 0/4 (0%) | 2/6 (33%) |
| Independent text acceptances | 0 | 0 |
| Cost or time per independently accepted exercise | undefined | undefined |

The first two corpus occurrences of pod express influence and leadership. The fixed vertical-order question cannot use either. Contrast-first retrieves two literal contexts by landmarks. For each, nad exchanges the upper and lower objects; na leaves the following instrumental expression incompatible. Both sources come from the same technical article. The ranking cues and answer templates were developed with knowledge of this corpus. This is a test of the value of context selection on known examples. It does not estimate its advantage on new material.

For both strategies, replacing odmietol with poprel leaves the model answer invariant; preskúmal fails to entail an answer about stance. Counts of distinct proposals over both strategies include two unsupported spatial contexts, two case conflicts, two invariant-answer trials and two unsupported stance trials (the refusal anchor was tried by both methods). Character-span replacement passed on all ten attempts. The number of independently confirmed grammatical substitutions is unmeasured. Two surviving trials are textually and semantically answer-changing by the authored rule, provisional until review.

## Exercise and review coverage

The listening pack contains ten items. Four are the published and derived statements in the two spatial families. Six come from isolated synthetic exercise families: a Q-only spatial contrast, an A-only refusal with a valid paraphrase, and a same-lemma grammatical person contrast. Four items are whole-lemma-free controls (two derived spatial statements, one question variant, one refusal variant). The second person form vezmeš is a grammatical alternative, not a whole-lemma-free control. Both spatial contexts describe related technical material. Complex conversational register is unresolved.

Production response evidence records semantic recognition, possible target-lemma spelling and intended-form use independently. The curated paraphrase Neprijal ju. has recognized meaning with both lexical fields false. An unfamiliar answer routes to review. This is a text experiment with transcribed input. It does not grade pronunciation or prove comprehension.

The selected sense/form tuple is recorded per run. The 10 per-item coverage records separate dictionary membership, published target anchor, synthetic/derived status, candidate, text approval, MP3 creation and listening review. Some raw tags collapse onto a single acoustic spelling, including six morphological tags for odmietol. No independent acoustic distinctions were claimed. A missing published vziať cell is recorded in the inventory and per-strategy metrics. Grammatical person is inapplicable to prepositional pod. Rejected mutation cells are retained separately in attempts.tsv; applicability outside the three requests is unassessed.

## Validation, costs and limitations

The observed failure-first mutation test and finite property checks verify that surrounding characters and selected occurrence are preserved. Haskell handles UTF-8, template selection, case conflicts, target placement and response evidence without custom foreign-function bindings. The local Python adapters keep research data parsing and speech integration outside those decisions. The pure Haskell kernel is small; larger parts of orchestration, serialization and review currently reside in Python.

Development checks cover all 13 original fixture families. Signals include answer invariance, binary-answer patterns, inflectional echoes, answer overlap, and target masking. The evaluator can expose an answer copied from the question or a same-lemma control. It cannot reliably establish absence of a shortcut. Clause redundancy, alternate readings, priors from physical plausibility, conversational naturalness and prosodic cues need independent review. The replay adapter exercises schema handling and abstention using authored responses. Live AI quality and comparative model costs are unmeasured. Five held-out text families remain separate. No independent labels or ratings were obtained. False acceptances, false rejections and automatic abstentions against independently reviewed material each have denominator zero. Actual model usage and direct incremental provider charges were zero. Reviewer time is unmeasured.

The neural assembler verifies three synthesized waveforms against decoded utterance positions, checks the gap interior and confirms answer signal. An earlier exact-length check caught a mismatch. The revised check permits up to one 576-sample frame of endpoint discrepancy and also checks waveform correlation for each utterance. Some earlier concurrent commands were interrupted. A subsequent replay reproduced the attempts ledger byte-for-byte and preserved both hashes and modification times for the acquisition cache and both take-family MP3s. Tests exercised a failed executable, timeout, malformed/no waveform output, schema error, empty utterance, reviewer reveal order and review error accounting. Concurrent writers should use the locking CLI wrapper. Power-loss durability and recovery across arbitrary corruption remain untested.

## Measured run

The ten decoded files contain 112.7 seconds of audio and occupy 908,859 bytes. Summed wall time across individual synthesis, assembly and decode checks was 178.2 seconds. Concurrent runs overlap. On the recorded runs, combined generation and mutation-verdict ledger creation took approximately 2–8 ms per lemma after acquisition. Placement auditing, manifest construction and tool configuration probing took approximately 5.9–6.0 seconds per lemma. These intervals include process startup. They exclude template design, corpus download and independent review. The candidate-to-independent-acceptance count at this checkpoint is 0 of 2 provisional published families; independently reviewed family acceptance is undefined (0 reviewed). Treat pending items as pending when interpreting yield.

Play the [shuffled playlist](../../experiments/slice/listening-review.m3u) before inspecting any transcripts. To record listening feedback, run `python3 review_tool.py audio listening-pack /tmp/audio-review.json` from experiments/slice. The blind text review command is separate. Audio is explicitly labeled experimental until text and listening review are complete.

## Proposed decisions

Retain a typed Haskell core and local adapter processes for the next experiment. Extend the proposed ADR-001 with per-item integrity metadata, replayable validation and a hash-checked render cache. Extend proposed ADR-002 with separate measures of retrieval hits, candidate yield and independently accepted coverage. Owner decisions remain the unit of required published provenance, approval of exact-form versus lemma-wide controls, permissible repairs, acceptable conversational register, reviewer and quality threshold. Keep repairs ineligible pending approval.

The next informative experiment would freeze the contrast plans and budgets before obtaining an unseen, lawfully usable conversational source split. Compare both methods blind, recording time spent authoring templates and independently reviewing each attempt. Until then there is no evidence-based cost per pedagogically accepted family or basis for production selection.

[CLI and replay commands](../../experiments/slice/README.md) · [Per-cell evidence](../../experiments/slice/sample/coverage.json) · [Per-strategy measurements](../../experiments/slice/sample/metrics.json) · [Blind MP3 pack](../../experiments/slice/listening-pack)
