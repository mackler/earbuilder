# Unseen-lemma grammatical contrast pilot

This experiment automatically selects new target lemmas from a pinned UD partition and generates first/second-person pairs with one question shared by all words. Only the grammatical construction was designed by a developer. For this experiment **unseen** means absent from the earlier explicit pilot and reference target lists. The forms must exist in the morphology dictionary. This experiment does not test open-ended word senses or lexical oppositions.

## Replay

Download UD Slovak-SNK r2.15 `sk_snk-ud-test.conllu` and `sk_snk-ud-train.conllu` from the [pinned release](https://github.com/UniversalDependencies/UD_Slovak-SNK/tree/r2.15), and obtain the morphology XZ following the [existing feasibility instructions](../feasibility/README.md). The generator checks the input digests. Run from experiments/slice:

```sh
runghc Main.hs unseen /tmp/vocab-ud215-test.conllu /tmp/vocab-ma.xz /tmp/unseen-test
runghc Main.hs unseen /tmp/vocab-ud215-train.conllu /tmp/vocab-ma.xz /tmp/unseen-train
```

Use a fresh output directory for each run. The Haskell counterpart and single-word substitution functions are pure. The Python adapters stream the dictionary, parse UD, serialize attempts and prepare review evidence. The verification implementation independently reconstructs the original sentence and compares morphology and answers. The separate lexical solver sees just S/Q and opaque item IDs. It checks whether finite-verb spellings imply a unique grammatical person, and abstains on conflicting evidence. Its lexicon shares the generator's source, so common source errors may survive. The masked solver has no semantic or world knowledge. An abstention is evidence only about this solver.

## Independent text review

Give the reviewer the blind packet or run the following from experiments/unseen in a terminal. Keep answer keys, source-to-variant mapping and solver output out of view until all sixteen initial answers are recorded.

```sh
python3 review.py run/train /tmp/independent-review.json REVIEWER_ID
python3 verify.py run/train /tmp/vocab-ud215-train.conllu /tmp/vocab-ma.xz /tmp/independent-review.json
python3 summarize.py run/train /tmp/vocab-ud215-train.conllu
```

Each variant requires nine pass/fail/inconclusive judgments. An independent text pass requires passing mechanics and all nine gates for both variants. Reviewer identity and independence are self-attested. New contexts, sense-level contrasts, target-free controls and human audio assessment would still be needed for broader acceptance. No credentials, external inference or transmission of source text are used.

Published sentences and their explicitly marked single-token adaptations are from UD Slovak-SNK r2.15, CC BY-SA 4.0, credited to Katarína Gajdošová, Mária Šimková and Daniel Zeman. Sentence and token IDs are retained. [Source and license](https://github.com/UniversalDependencies/UD_Slovak-SNK/tree/r2.15) · [Morphology research source](https://korpus.sk/en/corpora-and-databases/databases/morphology-database/)
