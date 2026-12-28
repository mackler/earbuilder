# Slovak exercise walking skeleton

This offline research CLI accepts one of three learner-selected lemmas, verifies two pinned data files, isolates a lexical occurrence, builds contrast candidates under two retrieval policies, records rejected attempts, and renders MP3s for review. A generated MP3 is a listening-review artifact. Promotion still requires pedagogical, source and listening review. No network inference, learner recording or automatic learner grading is involved.

## Reproduce

From the workspace root, obtain the two local datasets using the [feasibility instructions](../feasibility/README.md), and install the isolated Piper executable and Slovak Lili model following the [voice experiment](../../docs/feasibility/offline.md). The known GNU/Linux setup uses GHC 9.4.8 with its bundled libraries, Python 3.13, Piper 1.9.2 and FFmpeg 7.1.6. Set UTF-8 locale. Run from this directory, giving a new run directory or the directory for a prior run of the same lemma.

```sh
cd experiments/slice
runghc Test.hs
runghc StrategyTest.hs
runghc ReviewTest.hs
./run pod /tmp/vocab-ud215.conllu /tmp/vocab-ma.xz /tmp/pod-review /tmp/vocab-piper-env/bin/piper /tmp/sk_SK-lili-medium.onnx
python3 verify.py /tmp/pod-review
runghc Main.hs response odmietnuť 'Neprijal ju.'
```

Replace the lemma with odmietnuť or vziať and choose a new output directory for each run. A hash mismatch or adapter failure stops the run. Resume an interrupted render by repeating the command in the same run directory. A per-directory lock serializes CLI runs. Verified cached audio and pinned retrieval data are reused. The summary and validation manifests are rebuilt. A failed synthesis can leave an unreferenced staging MP3. No production dependency or service installation is required. The scripts invoke external commands using argument lists.

## Scope and experiment

| Lemma and selected form | Question under investigation |
|---|---|
| pod, static spatial relation with instrumental | Can switching vertical order change the supported answer with one token replacement? The same spelling also appears in idioms and figurative expressions. na requires a grammatical repair here. Two instances from one technical article test context variation but give weak register diversity. |
| odmietnuť, odmietol, masculine singular past participle | Can replacing rejection of an accusation yield a different entailed stance? A near synonym can leave the answer invariant. A verb of examination can leave stance unspecified. The separate synthetic production fixture elicits rejection of an offer and accepts a meaning-equivalent answer. |
| vziať, vezmem, perfective first person singular, contrasted with vezmeš | Can the person marking identify the actor without an overt subject? The published split lacks the selected form. The synthetic pair distinguishes grammatical person and is never counted as an authentic acquisition success. |

The morphological inventory stores raw SNK tags for the requested spelling. The typed target stores the intended sense, POS and feature bundle. CoNLL-U contributes independent raw occurrence tags, UD features, token number, literal source text and Unicode character offset. Spoken realization is unknown in the lexical inventory. A synthetic reading of a sentence is not an independent lexical pronunciation measurement. Lemma-spelling set matches in the placement audit are possible analyses, subject to homonymy.

Both strategies use the same verified treebank, lemma/form query, candidate templates, maximum two selected occurrences and maximum two substitutions per occurrence. Source-first takes corpus order before proposing a substitution and question. Contrast-first starts with the distinction (upper/lower object, stance or actor) and ranks the retrieved occurrences by compatibility before instantiating the question. For vertical order the ranking uses authored lexical cues for the two known landmarks. Equal caps permit earlier abstention. A single full corpus scan supplies eligible occurrences to both methods. There are no model calls or repeated attempts after a failed gate.

The comparison measures template-supported candidates. The templates and retrieval cues were developed with knowledge of the feasibility split. This is a development comparison with selection bias. A generalizable estimate requires freezing templates, selecting independent source contexts and obtaining blind Slovak judgments. The human effort invested in template design was not timed.

## Reading a run

- `inventory.json`, `target.txt` and `lemma-forms.txt` record the selected scope, morphological possibilities, attested token count and provenance. Coverage outside the selected scope is unmeasured.
- `attempts.tsv` records each strategy, original, span, UD analysis, substitution, resulting anchor, question, both proposed answers when supported, and verdict. Blank answers indicate abstention. Literal changes are checked before the semantic template verdict. The na conflict is a declared case-government rule for this construction. Unknown contexts are rejected for lack of a supported answer pair.
- `comparison.json` reports trials and distinct sentence locators with surviving candidates, separately from accepted exercises. The two pod anchors share a publication. They cannot establish independent learning transfer.
- `items.json` records origin, exact and possible-lemma placement, contrast purpose, alternative answers, advisory flags and review state. The synthetic Q-only pair changes which object the learner must name. The paired answer without the target is a distractor. The synthetic person variant contains another form of the same lemma. The A-only refusal item distinguishes lexical retrieval from meaning. Novel paraphrases need human review.
- Each review item has one MP3 containing S, Q, configurable silence (three seconds by default) and A. FFmpeg decodes the file; the renderer checks sample length, interior silence and audible signal after the pause. Three seconds is experimental. Pronunciation, naturalness and chance or prosodic cues are open review gates.

## Attribution

Published anchors and their identified single-word adaptations use UD Slovak-SNK r2.15 development data from Slovak Dependency Treebank / Slovak National Corpus, JÚĽŠ SAV. The release credits Katarína Gajdošová, Mária Šimková and Daniel Zeman. The data were converted to Universal Dependencies. Preserve the sentence locator and corpus contributor notice with exports. The project-authored questions, answers and synthetic fixtures are distinguished in the manifests. The local morphology data is used for research under the publisher's stated conditions. [UD edition, contributor credits and license](https://github.com/UniversalDependencies/UD_Slovak-SNK/tree/r2.15) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · [Morphology database](https://korpus.sk/en/corpora-and-databases/databases/morphology-database/)

## Product decisions still open

This slice tests a subset of R-02 and records gaps. It does not settle the full sense/form inventory. Synthetic controls and grammar fixtures exercise isolated gates; they cannot satisfy AC-06. A single substitution preserves the full remainder of the anchor, including punctuation. A proposed grammatical repair never receives credit. The three-second pause, lemma-wide control check, finite selection budget and typed template rules are experimental choices. No independently validated items, native listening judgments, learner mastery estimates or measured cost per accepted exercise are available.

The additional adversarial ledger in `probes.json` retains masked prompts, literal answer overlap, possible lemma echoes and paired-answer comparisons. These flags identify questions for review. Binary alternatives and semantic redundancy still require judgment. Run `python3 probes.py OUTPUT` to replay it.

## Review and measurements

Set VOCAB_PAUSE_SECONDS to 0.25–60 before running the CLI. A pause or model change invalidates the audio cache. For the recorded single-thread CPU configuration, put the isolated Piper environment on PATH and use ./piper_cpu.py as the PIPER_BIN argument. This adapter uses the installed Piper and ONNX Runtime libraries. No local HTTP service is required.

From experiments/slice:

```sh
python3 reliability_test.py
python3 review_test.py
python3 regression.py
python3 verify.py sample/pod sample/refusal sample/take
python3 report.py sample
python3 evidence.py sample
python3 review_tool.py pack sample /tmp/blind-listening
python3 review_tool.py text sample /tmp/text-review.json
python3 review_tool.py heldout sample /tmp/heldout-review.json
python3 evidence.py sample /tmp/text-review.json
```

A listener receives only the numbered MP3s. The adjacent key is for the study coordinator. Shuffle seed 4178 reproduces the supplied order. In text review the reviewer's own possible answers are saved before the proposed answer is revealed. Enter one record file per reviewer. Keep held-out results separate from development. The evaluator records automated abstention and reviewer disagreement. Where no independent verdict exists, a zero denominator means undefined.

The Haskell modules implement retrieval strategy selection, literal mutation, linguistic targets, placement checking and productive-response classification. Python adapters handle the pinned research formats, persistence, audio and review UI. The regression, reporting and verification scripts are experimental evaluation tools. Production promotion is outside this slice.

**Update 2026-12-28: current paths.** The source data now lives in the checkout's `data/` directory, fetched and checksum-verified with `builder/source_data.py fetch`. Run the snippet in [`builder/README.md` § Replaying older experiments](../../builder/README.md#replaying-older-experiments) first; it recreates the `/tmp` links to `data/` and points `/tmp/vocab-piper-env` at the image's Python and `piper` command. Run the remaining commands unchanged, from their documented directories. Other `/tmp` inputs and the output directories in this file keep their historical meaning; the text above records the commands as they were run.
