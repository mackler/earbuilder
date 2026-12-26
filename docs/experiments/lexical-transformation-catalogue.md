# Candidate transformations and their boundaries

A lexical relation proposes two senses. A usable exercise additionally needs a proposition that changes truth or value in this sentence, a common question about that proposition, and evidence that the rest of the sentence leaves it open. The following are research hypotheses. Only the rows marked tested had an executable classifier. A question here describes an information request, rather than a validated Slovak template.

| Relation | How to discover candidates | What to preserve and ask | Contextual validation or reason to abstain |
|---|---|---|---|
| Antonymy and degree | Sense-level opposite edges or ordered scalar glosses | Same scale, argument and inflection. Ask which endpoint or threshold holds | Relative adjectives need a comparison class. An opposite can reverse polarity without crossing the requested threshold |
| Converseness and semantic roles | Inverse frame relations, aligned participant roles | Ask who acts on whom | Converses often require exchanging subject and object. Reject if the unchanged frame cannot express both |
| Category membership and co-hyponymy (tested) | WordNet noun class or dictionary topic, then an opposing class | Retain the referent slot and its tag. Ask for its category | Domain, part and metaphor need different labels from a literal instance. Co-hyponyms sharing the tested category leave the answer unchanged |
| Spatial order and direction (tested) | Directional glosses | Same reference frame, path and case. Ask which direction | Distinguish orientation, movement and gaze. A motion verb may independently reveal direction |
| Temporal order (tested) and duration | Ordered glosses or event-duration predicates | Ask when relative to an identifiable event, or how long | Comparative reference may be missing. Duration adjuncts can duplicate the answer |
| Quantification and frequency | Quantifier scopes, interval or frequency scales | Same restrictor, scope and unit. Ask how many or how often | Agreement, negation, vague boundaries and scope can defeat substitution |
| Modality | Modal force and source of obligation/possibility | Keep complement, agent and scope. Ask what is permitted or required | Epistemic versus deontic readings and differing complement selection need adjudication |
| Completion and aspect | Aspect partners plus event-result frames | Ask whether an endpoint was attained | Perfectivity alone does not establish the intended real-world outcome. Tense and temporal adjuncts constrain substitution |
| Transfer and direction of action (possession tested) | Acquisition/relinquishment gloss predicates or transfer frames | Same participant perspective and object. Ask how ownership changes | A chance, message or borrowed object need not entail ownership. Check valency, idioms and participant roles |
| Change of state and causation | Result-state predicates and causative alternations | Ask what changed, or who caused it | Inchoative versus transitive frames may require a clitic or new argument. Presupposed prior state can stay constant |
| Manner | Troponymy with different manner features | Preserve event type. Ask how the action happened | Taxonomic proximity alone supplies no answer. An overt adverb can disclose it |
| Entailment and presupposition | Sense-specific inference with explicit proposition, polarity and scope | Ask about a consequence licensed by one alternative | Failure to entail is often “unknown,” not “false.” Negation, hypotheticals and reported speech alter commitments |

No evidence here establishes cross-lemma contextual validity for any row. Structured retrieval can nominate candidates in the tested rows. Contextual inference may use human annotation, curated frames or a model with independent review. No comparison establishes that a particular class requires AI.

## Research basis

Lexical substitution evaluates candidates in context. An exercise imposes a second constraint: the replacement must change the answer to a particular question. Entailment-based substitution research suggests checking what stays true as well as what changes. [SemEval lexical substitution](https://aclanthology.org/S07-1009/) · [Grounding Lexical Substitution in Entailment](https://aclanthology.org/2023.findings-acl.179/)

Role questions make predicate arguments explicit. An argument annotation can locate a participant without determining whether that participant gained ownership. Sense-level Slovak WordNet links offer a local source of hypotheses. [QA-SRL](https://dada.cs.washington.edu/qasrl/docs/emnlp2015_hlz.pdf) · [Slovak WordNet](https://korpus.sk/korpusy-a-databazy/databazy/wordnet/)

Minimal contrast sets and behavioral tests motivate keeping unchanged spans fixed and scoring sensitivity to targeted differences. Hypothesis-only NLI baselines motivate testing question and answer artifacts. Contrastive representation learning could rank promising contexts, but vector proximity does not establish a counterfactual answer. [Contrast sets](https://aclanthology.org/2020.findings-emnlp.117/) · [CheckList](https://aclanthology.org/2020.acl-main.442/) · [Hypothesis-only baselines](https://aclanthology.org/S18-2023/) · [SimCSE](https://aclanthology.org/2021.emnlp-main.552/)

An exercise-level inference and an assessment of learner proficiency have different evidence requirements. This study collected no learner responses or listening outcomes. [Council of Europe assessment resources](https://www.coe.int/en/web/common-european-framework-reference-languages/assessment)
