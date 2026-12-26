# Experimental investigation of contrastive semantic selection

## 1. Objective

Investigate contrastive semantic selection as a generalized method for constructing Slovak listening-comprehension exercises.

The previous comparative experiment produced substantially more candidate exercise families through LLM and hybrid generation than through deterministic semantic generation. After mechanical, model-based and structural validation, four of the five remaining candidates were question-target exercises.

Determine whether explicitly applying contrastive semantic selection, improving interrogative transformations, counterbalancing contextual information and allowing bounded iterative generation improves the yield of pedagogically valid exercises.

The principal objective is listening comprehension, not active production of the target vocabulary.

This is a bounded research experiment, not a mandate to develop additional production infrastructure.

## 2. Project orientation

Read all applicable repository instructions, requirements, acceptance criteria, exercise theory, architectural decisions and previous experimental reports.

In particular, examine:

- The lexical-semantic transformation catalogue.
- The deterministic lexical-semantic experiment.
- The LLM versus deterministic comparative experiment.
- The existing generation prompts and candidate ledgers.
- Independent evaluation instructions and previous automated judgments.
- The product owner's approved clarification concerning interrogative transformations of published declarative sentences.

Treat previously observed successes and failures as development evidence, not held-out evaluation material.

## 3. Relevant research

Investigate applicable established methods and incorporate their useful principles into the experimental design.

Include at least:

- Pica, Kang and Sauro (2006), Information Gap Tasks:
  https://doi.org/10.1017/S027226310606013X
- Gardner et al. (2020), Evaluating Models' Local Decision Boundaries via Contrast Sets:
  https://aclanthology.org/2020.findings-emnlp.117/
- Zhang et al. (2023), Exploring Contrast Consistency of Open-Domain Question Answering Systems on Minimally Edited Questions:
  https://aclanthology.org/2023.tacl-1.61/
- McLean, Kramer and Beglar (2015), The Creation and Validation of a Listening Vocabulary Levels Test:
  https://doi.org/10.1177/1362168814567889
- Kaushik and Lipton (2018), How Much Reading Does Reading Comprehension Require?
  https://arxiv.org/abs/1808.04926
- Relevant research on sentence–picture matching, lexical distractors, receptive vocabulary assessment, question semantics and information structure.

Distinguish evidence of successful application in other domains from evidence that a method is effective for the Slovak Vocabulary Builder.

Do not treat contrastive semantic selection as an established, independently validated pedagogical methodology merely because the project uses that term.

## 4. Definition of contrastive semantic selection

A contrastive semantic selection family consists of:

1. A statement supplying multiple distinguishable facts.
2. A target-bearing question selecting one of those facts.
3. One or more contrasting questions selecting different facts.
4. Corresponding answers supported by the statement.
5. Target-free distractor exercises.

The target's lexical meaning or grammatical information must determine which fact is requested.

For question-target families, prefer keeping the statement identical while changing only the target word in the question.

The learner must understand the question to select the appropriate information rather than merely recognizing familiar words.

For example, using synthetic illustrative sentences:

- Statement: Pred odchodom si daj dole pyžamo a natiahni si sveter.
- Question: Čo si máš obliecť?
- Answer: Sveter.
- Contrasting question: Čo si máš vyzliecť?
- Contrasting answer: Pyžamo.

The statement supplies the relevant information using different expressions from those appearing in the questions.

This example illustrates a promising mechanism but is not an independently approved exercise.

## 5. Generalized generation procedure

Investigate the following procedure.

1. Identify the target lemma, sense, grammatical form and published occurrence.
2. Identify what information the target conveys or what information request it could express.
3. Identify one or more semantically distinct, grammatically compatible alternatives.
4. Transform the published sentence into a question when appropriate.
5. Generate a situation containing distinguishable facts corresponding to the alternative questions.
6. Express the relevant facts using natural Slovak paraphrases that avoid lexical-matching shortcuts.
7. Generate corresponding answers.
8. Verify that every question is answerable within the supplied context.
9. Verify that the correct semantic answer changes with the target substitution.
10. Attempt to solve the exercises without understanding the target.
11. Reject, repair or regenerate defective candidates.

Investigate both source-first and contrast-first generation.

Do not require every word to fit a predefined semantic category.

Use the existing semantic transformation catalogue as a repertoire of possible reasoning strategies, rather than as a mandatory collection of executable templates.

## 6. Preservation of published sentences

Preserve the product owner's approved source requirements.

A published declarative sentence may be transformed into a question, provided that:

- The target word retains its exact inflected form.
- Its contextual lexical meaning and relevant grammatical interpretation are preserved.
- As much of the original wording, syntax and linguistic construction as practicable is retained.
- The resulting question is natural and grammatical Slovak.

Prefer minimally disruptive transformations.

Distinguish interrogative transformation from subsequent contrastive substitution. The latter must preserve all non-target words in the established question, subject to the existing requirements.

Investigate preservation at several levels:

- Target-word preservation.
- Immediate lexical context.
- Phrase preservation.
- Clause preservation.
- Syntactic relationships.
- Grammatical construction.
- Complete sentence preservation.
- Degree of edit required.

Do not rely exclusively on a word-retention percentage.

For instance, extracting an entire embedded interrogative clause may preserve the target's original linguistic construction despite removing other parts of the sentence.

Nevertheless, the product owner particularly values listening to complex authentic sentences. Shortening an authentic construction substantially must not automatically be considered equally desirable.

Record and independently assess these trade-offs.

Never misrepresent a source-derived question as a verbatim quotation.

## 7. Experimental arms

Use matched target populations, source material, model configurations and attempt budgets where appropriate.

### Arm A: General hybrid generation

Reuse the previous experiment's hybrid generation method without specifically requiring contrastive semantic selection.

This is the principal baseline for measuring the added value of the proposed construction strategy.

### Arm B: Explicit contrastive semantic selection

Require the generator to construct question-target exercises through contrastive semantic selection.

Supply structured morphological, lexical and source information.

Allow the model to discover appropriate semantic contrasts and question constructions.

### Arm C: Enhanced contrastive semantic selection

Extend Arm B with:

- Explicit source-preservation optimization.
- Multiple candidate generation.
- Adversarial feedback and repair.
- Systematic internal fact-order counterbalancing.
- Explicit semantic representations of the facts being selected.

Compare the contribution of these additional mechanisms through ablation experiments where practicable.

Do not attribute an improvement to a single modification if several experimental variables changed simultaneously.

### Additional baselines

Retain the deterministic approach and LLM-only approach as secondary comparison baselines where practical.

Retain statement-target generation as a comparison condition.

Report statement-target and question-target outcomes separately.

## 8. Iterative generation and validation

Investigate whether bounded generation and repair improve the yield of acceptable exercise families.

Suggested attempt budgets are one, three and five candidates or repair attempts per target opportunity. Confirm the budgets before beginning.

Where practicable, derive these comparisons from nested attempt histories rather than unrelated runs.

For every attempt:

1. Generate an exercise family.
2. Apply deterministic checks.
3. Perform semantic and adversarial evaluation.
4. Identify specific defects.
5. Repair or regenerate the candidate.
6. Preserve the attempt and its outcome.

Distinguish repairing a candidate from replacing it with a different exercise family.

The final evaluator must remain separate from the generation and repair feedback loop.

Do not repeatedly submit candidates to the held-out evaluator until one passes.

Measure improvement against additional generation time, model usage and cost.

## 9. Internal fact-order counterbalancing

Investigate and mitigate the tendency for the answer associated with the original target question to appear consistently earlier or later in the statement than the answer associated with the contrasting question.

Where natural and semantically valid:

- Reverse the order of the facts.
- Vary participant ordering.
- Vary which fact is associated with the target-bearing question.
- Vary the linguistic realization of each fact.
- Balance original and mutated question presentation.

Do not reorder events when doing so changes their chronology, causality or naturalness.

When a statement describes sequential actions, generate independently varied contexts rather than mechanically reversing clauses.

Randomization of exercise playback is not sufficient to eliminate internal ordering artifacts.

Measure whether a solver using only fact position can outperform an appropriate chance baseline after counterbalancing.

## 10. Number and structure of contrasting facts

Compare exercises containing two distinguishable facts with exercises containing three or more.

Investigate:

- Guessing probability.
- Number of meaningful alternatives.
- Lexical necessity.
- Sentence complexity.
- Memory demands.
- Naturalness.
- Ease of answer production.
- Source preservation.
- Generation yield.

Do not assume that more alternatives are necessarily better.

Distinguish the linguistic complexity desired by the product owner from irrelevant working-memory burdens introduced by the exercise design.

Include unrelated target-free controls as well as direct counterfactual variants, so that a learner cannot reliably infer the target being studied from the exercise family alone.

## 11. Explicit semantic representation

Investigate whether recording the intended propositions improves exercise generation and validation.

Represent, where useful:

- Entities.
- Events.
- Participants and semantic roles.
- Properties.
- Temporal and spatial relations.
- Relevant quantities.
- Conditions.
- Consequences.
- The information requested by each question.
- Semantically acceptable answers.

For each contrastive family, establish which proposition each question requests and why the statement supports the corresponding answer.

Distinguish propositions that are:

- Entailed.
- Supported by reasonable contextual inference.
- Contradicted.
- Underdetermined.

Do not equate failure to establish a proposition with establishing its negation.

Evaluate whether this representation improves the hybrid approach sufficiently to justify its implementation complexity.

## 12. Mandatory validation checks

Apply the existing acceptance criteria, including:

- Exactly one statement, one question and one answer in accordance with R-04.
- Correct target occurrence and placement.
- Target-free distractors.
- Verified source provenance.
- Exact target-form preservation during interrogative transformation.
- Literal contrastive substitution.
- Answerability.
- Grammatical correctness.
- Semantic answer change.
- Conversational naturalness.

Perform sentence-count and other structural checks before submitting candidates for expensive semantic evaluation.

Do not silently redefine what constitutes an acceptable sentence.

## 13. Adversarial evaluation

Investigate whether questions can be answered using any of the following shortcuts:

- Statement alone.
- Question alone.
- Question with the target word masked.
- Target grammatical features without lexical meaning.
- Shared word roots.
- Surface-word matching.
- Repetition of an entity appearing in the statement.
- Answer position.
- Negation patterns.
- Frequency of particular words.
- Original-versus-mutated sentence identification.
- Implausibility of a contrasting situation.
- Background knowledge.
- Repeated exercise-family patterns.

Test both members of each contrastive pair.

Where feasible, test additional grammatically compatible substitutions that could produce plausible alternative interpretations.

Evaluate whether the intended answer changes appropriately when the association between entities and facts is changed while the question remains constant.

Require independent semantic assessment of all claimed counterfactual answer changes.

A masked-input solver's failure does not independently prove lexical necessity. It only eliminates one possible route to an answer.

## 14. Experimental sample and methodology

Propose a bounded sample of previously unseen Slovak words across multiple parts of speech.

Include:

- A primary sample selected independently of ease of generation.
- A separately reported diagnostic sample selected to investigate particular construction strategies.

Freeze target selection, source partitions, generation budgets, model configurations and evaluation procedures before examining held-out results.

Use multiple independent model draws where feasible.

Retain all unsupported targets in the appropriate denominators.

Distinguish failures caused by:

- Missing source material.
- Inadequate semantic resources.
- Unsuccessful interrogative transformation.
- Failure to discover a contrast.
- Grammatical incompatibility.
- Insufficient source preservation.
- Invalid answers.
- Reliable shortcut strategies.
- Insufficient generation budget.

Do not interpret all unsupported cases as evidence against contrastive semantic selection itself.

## 15. Independent review

Complete independent review of previous experimental material where possible before using the resulting findings to redesign the system.

For the new experiment, prepare blinded, randomized review packets containing accepted candidates, rejected candidates and inconclusive cases.

The reviewer must derive possible answers before seeing:

- The proposed answer.
- The target lemma.
- The generation strategy.
- The automated judgment.
- The source and mutation identities.

After initial answer elicitation, evaluate grammaticality, naturalness, semantic necessity, counterfactual sensitivity and shortcut availability.

Then reveal the published source to assess preservation of its linguistic construction.

Record disagreements, uncertainty and reviewer effort.

Do not report automated model verdicts as independent human judgments.

## 16. Audio and learner evaluation

Render a small, explicitly identified listening-review pack using the existing Piper and FFmpeg workflow, subject to source permissions.

Each exercise consists of:

1. Spoken statement.
2. Spoken question.
3. Configurable response pause.
4. Spoken answer.

Shuffle target-bearing exercises, direct contrastive variants and unrelated distractors.

Avoid exposing target identities, answer keys or exercise-family structure before listening.

Evaluate:

- Intelligibility.
- Naturalness.
- Pronunciation.
- Prosody.
- Sentence complexity.
- Response-pause adequacy.
- Whether understanding the target was necessary.
- Whether guessing strategies remain successful.

Where the learner participates, distinguish comprehension of an individual exercise from acquisition and retention of vocabulary.

Investigate transfer to previously unheard contexts before making claims about mastery.

Do not fabricate learner responses or listening judgments if participation is unavailable.

## 17. Metrics

Report results separately by experimental arm, target placement, generation budget, part of speech, semantic strategy and sampling population.

Measure:

- Source acquisition coverage.
- Candidate-generation coverage.
- Source-preservation quality.
- Interrogative transformation success.
- Grammatical substitution success.
- Number of generated facts and question alternatives.
- Structural acceptance.
- Semantic acceptance.
- Adversarial rejection.
- Independent acceptance, rejection and abstention.
- Whole-family correctness.
- Target-free distractor yield.
- Shortcut-only solver performance.
- Improvement from regeneration.
- Generation time and model usage.
- Human review time.
- Cost and time per independently accepted family.

Report raw counts and appropriate denominators.

Distinguish the following:

- Candidate yield.
- Mechanically verified yield.
- Model-approved yield.
- Independently accepted yield.
- Independently approved listening-exercise yield.

Do not invent numerical acceptance thresholds or claim statistical generalizability from a small experimental sample.

## 18. Deliverables

Produce:

1. A documented review of the relevant research.
2. A frozen experimental protocol.
3. Revised generator and evaluator prompts.
4. Implementations of necessary experimental procedures.
5. Candidate and rejection ledgers.
6. Source-preservation measurements.
7. Counterbalancing and shortcut-evaluation results.
8. Comparative results across generation strategies and attempt budgets.
9. Blind linguistic-review materials.
10. An experimental MP3 listening-review pack.
11. A report documenting findings, limitations and recommendations.
12. Proposed exercise-theory and acceptance-criteria refinements where supported by evidence.

## 19. Scope and completion

Reuse existing Haskell domain representations, linguistic resources, validation mechanisms and audio infrastructure.

Prioritize pedagogical investigation over further software architecture development.

Do not introduce new production dependencies, broad refactoring or unrelated infrastructure.

Do not incur additional financial costs or transmit restricted linguistic data without product-owner approval.

Begin with a read-only preflight and present a bounded experimental plan, proposed sample sizes, required permissions, anticipated costs and stopping conditions.

After approval, execute the experiment and preserve reproducible evidence.

Conclude by answering whether explicit contrastive semantic selection improves exercise yield and quality, whether iterative repair is cost-effective, and whether the methodology generalizes sufficiently to justify incorporating it into the production exercise-generation engine.

A negative or inconclusive outcome is acceptable.

Stop after delivering the experimental results and recommendations. Await product-owner approval before further production development.

# Extension: Visual and multimodal contrastive semantic selection

Extend the proposed experiment to investigate the use of pictures and sequences of pictures as sources of semantic context for Slovak vocabulary exercises.

All previously specified objectives, linguistic requirements, evaluation criteria, source-preservation requirements, and experimental controls remain in force except where explicitly modified below.

## 1. Motivation

A visual representation can communicate information to the learner without supplying Slovak lexical information that might enable the learner to answer a question without understanding the target word.

Visual context may also allow substantially greater preservation of published Slovak sentences, because the visual context can be constructed to accommodate the source sentence rather than requiring extensive modification of that sentence.

Investigate these possibilities empirically.

## 2. Additional experimental arms

Retain all previously specified audio-only experimental arms.

Add:

**Arm D — Visual contrastive semantic selection**

The picture supplies the principal contextual information necessary to answer the spoken question. The statement may simply direct the learner's attention to the picture.

**Arm E — Multimodal contrastive semantic selection**

The picture and spoken statement supply complementary contextual information. The learner must combine relevant information from both modalities with an understanding of the question.

Use the same target words, inflected forms, source material, and comparable generation budgets across experimental arms wherever practicable.

Do not silently exclude visually difficult words from the evaluation population.

## 3. Exercise format

Retain the three-sentence exercise format:

1. Spoken statement.
2. Spoken question.
3. Spoken answer, following a pause for the learner's response.

One or more pictures may be displayed before or during the exercise.

The exercise remains principally an exercise in listening comprehension and, secondarily, spoken production.

The target word appearing in the spoken question remains especially desirable.

The learner must not be required to read written Slovak in order to solve the exercise.

## 4. Scope of visual representation

Do not assume that pictures are applicable only to concrete nouns, physical objects, or spatial prepositions.

Investigate their applicability to at least the following semantic categories:

- Objects and entities.
- Spatial relationships.
- Direction and movement.
- Physical actions.
- Physical characteristics.
- Facial expressions.
- Emotional states.
- Body language and gestures.
- Social interactions.
- Possession and transfer.
- Change of state.
- Temporal relationships.
- Quantity and quantification.
- Comparison.
- Intentions and decisions.
- Abstract relationships.

Consider single pictures, contrasting pictures, diagrams, and sequential pictures representing events.

Investigate the limits of visual representation, especially where the interpretation of a picture depends on uncertain assumptions about a person's emotions, intentions, knowledge, or motivations.

Do not treat an ambiguous visual interpretation as an established fact.

## 5. Contrastive semantic selection

A preferred visual exercise family has the following characteristics:

- The same picture or sequence of pictures establishes multiple distinguishable facts.
- The spoken question contains the target word in the exact inflected form being taught.
- Understanding that word allows the learner to select the relevant fact.
- Substituting a semantically contrasting word produces a question with a different correct answer.
- The picture remains unchanged across the contrastive variants.
- The surrounding wording of the question remains unchanged wherever required by the existing strict substitution criterion.
- The target-containing question is derived from a published Slovak sentence in accordance with the existing source-preservation requirements.

Also investigate the inverse strategy: keeping the question unchanged while varying the picture so that different answers become correct.

Treat this inverse strategy as complementary to, not a replacement for, lexical substitution.

If Slovak grammatical agreement, case government, or other linguistic constraints prevent strict one-word substitution, record that limitation explicitly. Do not count relaxed substitutions as satisfying the strict acceptance criteria.

## 6. Source-sentence-first visual generation

Investigate a generation strategy in which:

1. A suitable published sentence containing the exact target word-form is retrieved.
2. If necessary, the declarative sentence is transformed into a grammatical question while retaining the exact target word-form and as much of the original sentence as possible.
3. The semantic information needed to answer the question is identified.
4. One or more contrastive questions are constructed.
5. A visual scene is designed in which the questions have distinguishable, unambiguous answers.
6. Any necessary spoken statement is generated.
7. The exercise family is independently validated.

Compare this strategy with visual-scene-first generation.

Measure whether source-sentence-first visual generation improves source retention, exercise yield, naturalness, and semantic validity.

## 7. Adversarial validation

Extend the existing adversarial validation procedure to include:

- **Picture-only test:** Can the correct answer be inferred from the picture without hearing the question?
- **Masked-target test:** Can the correct answer be determined from the picture and the remainder of the spoken question when the target word is unavailable?
- **Question-only test:** Can the correct answer be inferred without seeing the picture?
- **Lexical substitution test:** Does changing the target word change the correct answer while keeping the picture fixed?
- **Visual substitution test:** Does changing the depicted facts appropriately change the answer to an unchanged question?
- **Visual salience test:** Can the learner guess the answer by selecting the largest, most prominent, unusual, or centrally positioned object?
- **Positional bias test:** Is the correct answer disproportionately associated with a particular location within the picture?
- **Ambiguity test:** Are multiple interpretations of the picture reasonably possible?
- **Cross-modal leakage test:** Does the spoken statement disclose the answer without requiring comprehension of the target word?
- **Text leakage test:** Does written text appearing within the picture disclose information that should instead be obtained through listening?

Where appropriate, construct adversarial variants that change object positions, colours, prominence, identities, or presentation order without changing the intended semantic relationship.

Distinguish evidence that an exercise requires semantic comprehension from evidence that the learner happened to answer correctly.

## 8. Visual generation technologies

Investigate and compare the feasibility of:

- Deterministically generated scenes.
- Compositions of reusable visual assets.
- Public-domain or appropriately licensed images.
- AI-generated pictures.
- AI-generated sequences of pictures.

Consider hybrid approaches in which an LLM specifies the semantic content of a scene in a structured representation and a deterministic renderer produces the picture.

Distinguish the intended scene specification from what is actually visible in the rendered image. Validate both.

Evaluate:

- Semantic accuracy.
- Controllability.
- Reproducibility.
- Visual ambiguity.
- Ability to generate minimally contrasting scenes.
- Computational requirements.
- Monetary cost.
- Licensing.
- Maintainability.
- Suitability for local execution.
- Availability of free and open-source implementations.

Do not prematurely commit to any particular visual generation technology.

## 9. Distractor exercises

Investigate the reuse of pictures across exercise families, including questions that do not contain the target word or its inflectional relatives.

The presence of a particular picture must not reliably indicate which word is being taught.

Evaluate whether a learner could memorize associations between a picture and an expected answer instead of learning the meaning of the spoken target word.

Include previously unseen visual scenes when testing generalization.

## 10. Evaluation

In addition to the previously specified metrics, report:

- Accepted exercise yield by semantic category.
- Accepted exercise yield by part of speech and target inflected form.
- Published-source sentence retention.
- Strict contrastive substitution success rate.
- Visual ambiguity rate.
- Visual generation failure rate.
- Resistance to nonsemantic guessing strategies.
- Human judgments of visual interpretability.
- Human judgments of linguistic naturalness.
- Generation time and cost per accepted exercise.
- Potential working-memory demands.
- The relative strengths and weaknesses of audio-only, visual, and multimodal exercises.

Distinguish automated validation, independent human review, and actual learner testing. Do not claim that pedagogical effectiveness has been demonstrated merely because an automated evaluator approves an exercise.

## 11. Deliverables

Produce a small end-to-end collection of representative exercises containing:

- The original published Slovak sentence and its provenance.
- Any interrogative transformation.
- The target lemma and exact inflected form.
- The generated visual scene.
- The statement, question, and answer.
- The contrastive variants and distractor exercises.
- The generated Slovak audio.
- Validation results.
- Explicit explanations of rejected candidates.

Include representative failures as well as successes.

Use a minimal presentation mechanism sufficient to evaluate the visual exercises. Do not build a production graphical user interface at this stage.

Preserve the existing ability to generate and use self-contained audio-only MP3 exercises.

## 12. Research objective

Determine whether visual and multimodal context can significantly improve the generation of natural, authentic-source-based Slovak vocabulary exercises whose successful completion requires understanding the spoken target word.

Determine which semantic categories particularly benefit from visual context, which are better served by audio-only context, and whether a future intelligent exercise generator should select its presentation modality according to the linguistic and semantic characteristics of each target word and source sentence.

Do not assume that every word must be teachable through every modality.
