# Acceptance criteria

Status: proposed operational tests derived from requirements. These are quality
gates, not claims of absolute proof. Use pass/fail/uncertain/not-applicable,
with reasons and evidence. Uncertainty on a required gate blocks production
promotion until reviewed. Synthetic fixtures can test specific gates without
satisfying provenance; never confuse pedagogical pass with production approval.

## Exercise-level gates

| ID | Gate | Pass condition / rejection trigger |
| --- | --- | --- |
| AC-01 | Structure (R-04) | Exactly the required S/Q/A utterances and question-to-answer response pause in audio. Text boundaries are explicit. |
| AC-02 | Natural Slovak (R-03) | All utterances grammatical, coherent, idiomatic and plausible in conversational context; reject unnatural literal mutations. Assess complexity at corpus level. |
| AC-03 | Answerability (R-04,R-09) | Answer follows from S and Q with ordinary, bounded background knowledge. Reject ambiguity or unsupported conclusions; record alternative acceptable answers. |
| AC-04 | Morphology (R-02) | Intended form, lemma, part of speech, features and sense match the utterance; ambiguity recorded, no invented forms. |
| AC-05 | Placement (R-05,R-08) | Actual target occurrences match declared placement; controls omit the target according to the chosen exclusion policy. |
| AC-06 | Provenance (R-06) | Keep the accurately attributed verbatim source and exact occurrence. A natural source-derived question qualifies if the exact target form, sense and relevant construction survive. Record changes and label the derivative. Apply AC-07 after this step. |
| AC-07 | Minimal mutation (R-07) | Target anchor substitution preserves other anchor text and grammaticality, with other S/Q/A changed only as necessary; unresolved exceptions explicitly flagged. |
| AC-08 | Counterfactual sensitivity (R-09) | In listening contrasts, a valid alternative changes the correct semantic answer with non-target evidence held fixed as far as possible. In production, paired situations elicit different meanings; do not require impossibly unique phrasing. |
| AC-09 | Target necessity (R-09) | No reliable solution using other given information while bypassing the intended target information. Masking and counterfactual probes documented. |
| AC-10 | Lexical independence (R-09) | No reliable solution by matching strings, inflectional variants or shared roots between utterances. |
| AC-11 | Non-redundancy (R-09) | Other clauses or outside knowledge do not independently establish the answer. |
| AC-12 | Surface-cue independence (R-09) | Superficial negation, word order, regular answer patterns, prosody, or other unintended signals do not reliably reveal the correct answer; grammatical cues that are themselves the intended target are legitimate. |
| AC-13 | Unprimed production (R-05,R-09) | For A-only exercises, target is absent from audible S/Q. Model answer uses target form naturally; record acceptable paraphrases separately from evidence of target retrieval. |
| AC-14 | Audio fidelity (R-04,R-10) | One playable MP3 per exercise; Slovak voice and pronunciation reviewed, correct order and no accidental omissions or target emphasis, enough silence for spoken response. |
| AC-15 | Auditability | Stable identifiers connect form, family, source, mutation, text, validation results, and audio; errors retain clear reasons. |

## Family and corpus gates

- FC-01: All family variants are independently coherent and validated, including
  controls. Substitution and source provenance can be inspected.
- FC-02: Target and distractor variants do not differ systematically in
  complexity, voice, pauses, or answer style in a way that reveals placement.
- FC-03: Coverage is reported against an approved finite morphological and
  sense inventory; every gap has a reason. Syncretic forms are not falsely
  counted as independent acoustic contrasts.
- FC-04: Varied contexts and semantic/grammatical contrasts per applicable
  form are recorded. Counts and acceptable exception policy are undecided.
- FC-05: Presentation is not ordered by target placement or correct answer.
  Evaluate answer distribution, item/family leakage and repeated-context
  memorization; use fresh contexts to judge generalization.
- FC-06: When evaluating automated validators, distinguish held-out families
  from development fixtures, version prompts/model settings, and report false
  acceptance, false rejection, uncertainty and review evidence.

## Validation procedure

1. Run deterministic checks (UTF-8, S/Q/A count, declared fields, target
   analysis, exact mutation diff, provenance completeness, file readability).
   A spelling-only check is not reliable lemmatization.
2. Verify source and morphology using approved resources and licensing.
3. Obtain semantic and naturalness judgments; inspect proposed acceptable
   alternative answers and entailments.
4. Run adversarial probes described in exercise-theory.md; include masking,
   root matching, redundant information, answer patterns and counterfactuals.
5. Evaluate conflicting or uncertain results under the approved review policy.
6. Render audio only for approved exercises and verify duration, silence,
   sequence and pronunciation. Retain per-exercise results.

## Reference evaluation

Use examples/valid/ to test candidate pedagogical passes and examples/invalid/
to test known failure modes. Their labels are provisional expert-review
targets, not ground truth. Each fixture specifies the scoped gate and why.
All fixtures are original synthetic examples and deliberately lack authentic
provenance; AC-06 is not passed by any of them.

A validator that merely approves all fluent text fails this evaluation.
Before deployment, build an independent Slovak-reviewed and sourced corpus,
set numerical thresholds with the owner, and evaluate on unseen families.
No test metrics or coverage targets have been invented.
