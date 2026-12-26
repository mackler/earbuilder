# Frozen pilot protocol

Use UD Slovak-SNK r2.15 test in file order, with SNK morphology 2015-02-05. Eligible targets are new relative to previous explicit fixture and pilot target inventories (not claims about model pretraining). Take at most one family per lemma, up to eight. Scan all sentences; use no lemma-specific question, lookup cue, sense list or alternative. No adaptation of the rules to held-out judgments.

Test grammatical person. Select a single finite indicative lexical root in first or second person singular without an explicit subject. Use a declarative sentence ending in a period with at most 20 word tokens, no second finite verb and no other first/second-person token. Look up the observed surface and original XPOS tag in the independent morphology dump; toggle person a/b while holding other characters fixed. Require one unambiguous alternative surface and an exact one-word replacement. Preserve source text, case and locator. Evaluate each direction with the same speaker/addressee question. These variants test grammatical competence; same-lemma variants are not lemma-free distractors.

Mechanical verification must be reported separately from independent judgments on naturalness, necessity, alternative interpretations and shortcut resistance. Review both variants before counting a family. No reviewer data means zero independently accepted families and an undefined acceptance rate. No paid inference or external transfer of sentence text.

## Additional independent slice

The designated test split yielded zero eligible roots. Preserve it as a negative result. Apply the exact same person rule, filters and eight-lemma budget to the previously unused train partition of the same pinned release. Its official name denotes the upstream UD designation. It has not been used to train or tune this generator. Report the partitions separately. No rule change based on their sentences.
