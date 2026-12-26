# Exercise theory

Status: proposed methodology. This is an engineering hypothesis to test,
not a claim that it guarantees learning or has been experimentally validated.

## Vocabulary as information

A target is a lemma/sense and, when relevant, a specific morphological form.
An exercise consists of statement S, question Q, and model answer A. The
learner normally hears S and Q, responds during silence, then hears A.
A listening exercise is useful when the information relevant to A depends
on the target's lexical meaning and/or inflection in S or Q.

Semantic knowledge and grammatical knowledge can be tested separately.
For example, a learner may know the meaning of vziať but fail to identify
who will take something when hearing vezmem versus vezmeš.

## Contrastive families

Start with a published target-bearing sentence and designate its occurrence
(S, Q or A). Create alternatives by substituting another word at that
occurrence. Preserve the rest of the anchor sentence exactly when doing so
produces grammatical and natural Slovak; adapt the other sentences to preserve
answer correctness. Prefer alternatives that result in different answers to
the same question (if Q itself is the anchor, it is the question that changes).

A single-word literal substitution is the stated requirement, not permission
to silently change agreement or case elsewhere. Incompatible alternatives
should be rejected or flagged; see the open question about minimal grammatical
repair and multiword forms.

For listening exercises, a useful counterfactual is two fully valid scenarios
with the same non-target evidence and differing target words, where the set
of acceptable answers changes. A counterfactual should ideally change the
answer, not merely its wording. For a target located in Q, the statement can
stay fixed while the target changes which fact is requested. For production,
mutating A alone may make it incorrect for the original S/Q; update S or Q
appropriately and assess elicitation of the word separately.

## Placement patterns

| Pattern | S | Q | A | Evidence |
| --- | --- | --- | --- | --- |
| S-only | target | absent | absent | Receptive understanding in context |
| Q-only | absent | target | absent | Receptive understanding of the requested information |
| A-only | absent | absent | target | Intended productive retrieval |
| Mixed | any | any | any | Practice, potentially primed/repeated evidence |
| Control | absent | absent | absent | Target-free distractor |

For each pattern, inspect occurrences of the form as well as the lemma and
related roots. Presence alone says nothing about actual necessity. Mixed
patterns are allowed, but must not be mislabeled as unprimed production.
Whether the control must exclude only the form or every form/derivative of
the lemma is unresolved; use the conservative exclusion of the entire lemma
in provisional fixtures.

## Adversarial validation

Try to solve the exercise without knowing the target:
1. Mask the target occurrence(s) and consider all plausible alternatives.
   Is the answer recoverable from the remaining evidence?
2. Try surface strategies: matching roots across S/Q, answer echo, syntax,
   negation, word order, grammatical gender of unrelated nouns, collocations,
   known family ordering, answer length or audio cues.
3. Compare real counterfactuals; test all variants, not just the intended one.
   If both variants support the same semantic answer, reject the contrast.
4. Seek alternative interpretations, world-knowledge shortcuts and hidden
   assumptions. If answerability relies on a merely plausible consequence of
   the target, prefer a question whose answer follows more directly.
5. Check whether the model answer is merely one of several good alternatives.
   A valid paraphrase is not evidence of failure to understand. In production,
   only actual use of the requested word can demonstrate its retrieval.
6. Assess family-level biases over many exercises. A yes/no question can be
   useful diagnostically but chance success is high. Open-ended questions,
   varied contexts and out-of-family tests reduce shortcut learning.

Masking alone is not decisive: an evaluator may infer the missing word from
context or already know the item. Use independent semantic judgments,
counterfactuals, heuristic tests and reviewed examples together. Record
uncertainty rather than treating an LLM's judgment as a proof.

## Contrast selection

Possible relationships: antonyms, alternatives in a category, converse
relations, spatial/temporal order, degree, quantity, frequency, modality,
manner, verb aspect, and grammatical distinctions in person/number/case/etc.
Choose a distinction appropriate to the target's sense in that sentence.
Opposites are useful, but not required. Near synonyms may be excellent
practice contrasts but fail if their answers cannot differ meaningfully.

Illustration (synthetic): Kľúče sú pod knihou. / Kľúče sú nad knihou.
Question: Ktorý predmet je vyššie? Answer: Kniha. / Kľúče.
The lexical substitution alone changes the relevant spatial relation.
Vary object order and use contexts that do not make physical plausibility
a reliable clue. This example still requires linguistic review and provenance
before production use.

## Form coverage and limits

Use actual attested/grammatically licensed forms. Slovak has inflectional
syncretism, homonymy, analytic constructions, aspect and imperfect paradigms.
The same sound may realize several grammatical feature bundles; contexts
may identify the grammatical interpretation, but audio cannot distinguish
acoustically identical forms. Do not promise independent acoustic testing in
such cases. Enumerate and document exceptions, ambiguity and gaps.

## Candidate pipeline

Input -> lexical/morphological analysis -> coverage targets -> source
retrieval -> family and contrast design -> exercise generation -> structural,
linguistic, provenance and adversarial checks -> review/repair or rejection
-> audio rendering and verification -> randomized practice packaging.

Keep generator and evaluator prompts versioned separately from the product
specification. Preserve seeds and outputs for regression testing; keep
model/provider/version/configuration with judgments when available. Retry
budgets, human review and promotion thresholds need owner approval.
