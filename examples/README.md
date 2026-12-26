# Evaluation fixtures

JSON files are UTF-8 arrays of independent or paired items. Fields are a
starter fixture convention, not the final application schema.

- valid/: candidate passes for specifically named pedagogical gates only.
- invalid/: examples expected to fail a named gate, even if the Slovak is fluent.
- All are synthetic (created for discussion), not published quotes, not a
  production corpus, and not independently reviewed by a native speaker.
- AC-06 (published source provenance) is intentionally not satisfied.
- 'expected' is a hypothesis for review. A disagreement is an opportunity to
  refine either the fixture or the rubric with the owner.
- Paired variants show the intended counterfactual; evaluate every variant.
  A control is not evidence of knowledge of the target. For productive
  examples, a semantically correct paraphrase is possible and should not
  automatically be graded wrong for comprehension.
- Add new failure fixtures when a faulty item is discovered. Maintain separate
  held-out families before using this material to tune an evaluator.
