# Slovak Vocabulary Builder — pre-architecture technical feasibility study

25 December 2026

## Contents

1. [Executive summary](#section-1)
2. [Linguistic sources and permissions](#section-2)
3. [Morphology, generation and adversarial validation](#section-3)
4. [Languages, architecture, costs and performance](#section-4)
5. [Dictionary and speech synthesis experiments](#section-5)
6. [Final evidence and outstanding decisions](#section-6)
7. [Proposed ADR 001 — Local typed core](#section-7)
8. [Proposed ADR 002 — Source and validation evidence](#section-8)
9. [Reproduction instructions](#section-9)

<a id="section-1"></a>

## Executive summary

**Recommend a local Haskell core for a future approved slice, with source, inference and audio tools behind process boundaries. Defer production selection until a reviewed family clears the source, linguistic and listening gates.** Source availability and pedagogical yield pose greater demonstrated risks than language interoperability.

| Question | Evidence and decision consequence |
|---|---|
| Can the sources supply target forms and examples? | The morphological database returned all 11 requested spellings. Only six had exact lemma/form occurrences in the UD development split. A form, a sense and a usable conversational context require separate evidence. [Source evaluation](#section-2) · [Linguistic experiments](#section-3) |
| Does strict substitution work? | Six substitutions preserved the literal remainder. One provisionally changed the supported semantic answer while retaining grammaticality. Two selected anchors are too few to estimate general yield. [Contrasts and validation](#section-3) |
| Can the stack stay small? | All four candidate languages read Slovak data. Haskell invoked local tools and handled schema failure over loopback. A separate Python application service has no demonstrated need. [Engineering, architecture and cost](#section-4) |
| Is audio delivery feasible? | Local synthesis and MP3 verification worked for two speeds. Independent judgments on register, pronunciation and prosody remain necessary. [Offline dictionary and voice](#section-5) |
| Can we measure learning or automate promotion? | Five of 13 development families triggered simple signals. Independent labels and learner responses are absent. No defensible estimate of validator accuracy or mastery. [Method and review packet](#section-9) |

R-01–10 are expressed requirements. Existing AC/FC gates and the theory are provisional operational guidance. Zero-spend pilots, 11 diagnostic spellings and three seconds of silence are experimental choices. Research authorization covers this study only.

### Risks and owner decisions

| Risk / open question | Impact | Evidence or decision needed |
|---|---|---|
| Research-only or edition-specific rights | Retrieved anchors may be ineligible for audio or external inference | Confirm publication, adaptation, redistribution and processing terms separately. |
| Syncretism, analytic forms, homonyms and lexicalized senses | False completeness | Approve a finite inventory, multiword policy and treatment of impossible cells. |
| Agreement repair or sense shift | Inflated mutation yield | Keep strict outcomes visible. Owner decides whether repairs ever qualify. |
| Shortcut solving or rejecting valid paraphrases | Misleading assessment | Separate semantic answer, form production and grammar. Decide control exclusion and thresholds after blind review. |
| Source availability and register | Written citation may make a poor oral prompt | Specify unit of authenticity, desired register and missing-example policy. |
| Model drift, biased evaluation and cost | Unreproducible judgments or repeated waste | Approve any external provider, budget, corpus transfer, retry limits and review routing first. |
| Prosodic cues or insufficient pause | Technically valid MP3 can reveal or truncate an answer | Independent blind listening, learner pace and pause decision. |
| Missing independent review | Unknown false acceptance, rejection and naturalness | Reviewer supplies held-out gate labels and listening judgments before promotion. |

The alternative is a Python local monolith with the same contracts if NLP experimentation outweighs static modeling. Rust and Scala remain viable. Keep provider and database selection provisional. The experiments are isolated from production and existing requirements. See the proposed ADRs and the repository's open questions before implementation.

[Final disposition, additional experiments, listening files and unresolved evidence](#section-6)

<a id="section-2"></a>

## Linguistic sources and permissions

Reviewed 2026-12-25. Retrieval, local analysis, anchor adaptation, MP3 redistribution and provider upload are separate operations. For this pilot the morphology dump, UD split and Kaikki extract supplied machine-consumed data. No external model received an anchor. Provider terms, export permissions and downstream attribution need their own review even for a publicly searchable collection. No access SLA or guaranteed API quota was verified for any candidate.

| Source and authority | Data, coverage and access | Rights, limitations and role |
|---|---|---|
| Slovak Morphological Database, JÚĽŠ SNK, download 2015-02-05 | Academic lexicon, about 99,000 lemmas per publisher. Compressed UTF-8 lemma/form/tag rows. Anonymous offline download succeeded. Multiple tags can share a spelling. No gloss, sentence, account or service needed for the dump. | The site says research only and lists AGPLv3, CC BY-SA 4.0 and GFDL 1.3. Record this tension and obtain production clarification. Strong research inventory candidate, with analytic forms, missing cells and sense-specific restrictions requiring review. [Publisher](https://korpus.sk/en/corpora-and-databases/databases/morphology-database/) |
| Dictionary portal, JÚĽŠ SAV | Multiple editorial dictionaries and a form-oriented noun example resource. Quality, date, sense numbering, phrase/sentence distinction and register depend on the edition. Public landing page returned a JavaScript browser check. | No approved automated entry access, bulk license, adaptation or external processing established. Preserve dictionary, edition, sense and citation if permission obtained. Noun examples cannot establish verbal coverage. [Portal](https://slovnik.juls.savba.sk/) |
| Slovak National Corpus, written collections | Broad published usage with concordances and bibliographic metadata, tagged corpora and genre-specific subsets. Limited anonymous WWW search includes older prim-6.0. Registered research access and downloadable frequency lists offer different evidence. Frequencies do not identify sentences or senses. | Conditions include source identification, noncommercial use and a 100-word continuous citation limit. These do not establish a right to automate collection or make derivative audio. No authenticated search or bulk text retrieval attempted. [Access conditions](https://korpus.sk/en/searching-the-corpora/search-with-no-registration-2/) |
| Spoken Slovak, s-hovor-7.0 | 851 hours in the announced release. Word, lemma or pronunciation searches with aligned transcripts. Contemporary speech is closest to the register requirement, though oral histories differ from everyday conversation. Transcribed turns can lack full sentence boundaries. | Free registration required. No credentials, offline redistribution permission, rate agreement or consent for third-party processing established. Prefer as a register reference pending an agreement. [Release](https://korpus.sk/en/7th-version-of-the-corpus-of-spoken-slovak-released/) |
| MorphoDiTa and MorfFlex SK 170914, ÚFAL | Standalone analysis/generation/tagging, C++ library and bindings. Slovak positional tags differ from SNK tags. A context tagger can rank analyses. Neither a generation result nor tagger confidence establishes sense, defectivity or attestation. No published examples provided by the tool. | MPL 2.0 software, Slovak models CC BY-NC-SA with upstream conditions. Offline data/model download exists. Guesser output needs explicit status. Plausible independent adapter, not benchmarked here. Check attribution and noncommercial scope before distribution. [Tool and models](https://ufal.mff.cuni.cz/morphodita) · [Model manual](https://ufal.mff.cuni.cz/morphodita/users-manual) |
| Universal Dependencies Slovak-SNK r2.15 | Manually annotated source treebank converted to UD. Offline CoNLL-U supplies token, lemma, features, heads, relations and sentence IDs. Fiction, news and nonfiction. Successful anonymous dev-split download. Sparse attestation, no exhaustive paradigms or sense IDs. | CC BY-SA 4.0. Preserve contributors, original IDs, notices, modification status and share-alike terms. Verify publication attribution beyond the treebank before promoting any family. First reproducible sentence evidence. [Treebank](https://universaldependencies.org/treebanks/sk_snk/) · [Pinned edition and license](https://github.com/UniversalDependencies/UD_Slovak-SNK/tree/r2.15) |
| Wiktionary and Kaikki/Wiktextract | Community-edited senses, glosses, forms and variable examples. Slovak page described extraction from enwiktionary 2026-10-01, postprocessed JSONL 55 MB. The ruka entry lists anatomical and metonymic senses and inflections. Raw extraction is preferred by maintainer, mixed-language and much larger. Extraction errors are published. | Offline bulk possible. Snapshot churn and the announced deprecation of the postprocessed product affect reproducibility. Original entries generally CC BY-SA/GFDL, embedded quotations can have other terms. Distinguish lexicographer examples, quoted attestations and generated tables. No blanket upload right for quotations. The downloaded extract yielded zero exact matches in attached examples for the eleven diagnostic requests. [Offline pilot](#section-5) [Dataset](https://kaikki.org/dictionary/Slovak/index.html) · [Entry](https://kaikki.org/dictionary/Slovak/meaning/r/ru/ruka.html) · [Rights](https://en.wiktionary.org/wiki/Wiktionary:Copyrights) |

No single candidate demonstrates a sense-indexed licensed full sentence for each applicable form. Combine an inventory with UD occurrence retrieval for research, then assess dictionary sense links and spoken register separately. Disagreement between sources is informative, especially if they share upstream annotation traditions. None of the examined paradigms independently defines the pedagogical inventory.

<a id="section-3"></a>

## Morphology, generation and adversarial validation

### A and B · Can a paradigm row supply a usable anchor?

Hypothesis: a generator can supply diagnostic spellings more readily than a small treebank can supply same-form sentences. For each of 11 lemmas, preselect one spelling, stream the morphology dump, and search one fixed UD development split. Original eight cover irregularity, auxiliary use, quantification, agreement, government and contextual meaning. Add zámok for homonymy, báť sa for obligatory reflexive material, and brať for aspect and analytic constructions. The probe looks up báť as the lexical component. It does not count a bare verb as a complete reflexive construction.

| Lemma | Requested | Distinct surfaces / tagged rows | Matching UD tokens |
|---|---|---:|---:|
| vziať | vezmem | 15 / 30 | 0 |
| byť | som | 23 / 38 | 5 |
| odmietnuť | odmietol | 15 / 30 | 1 |
| všetok | všetky | 14 / 56 | 7 |
| ruka | rúk | 9 / 14 | 4 |
| pekný | pekná | 37 / 168 | 0 |
| pod | pod | 2 / 5 | 6 |
| už | už | 1 / 3 | 11 |
| zámok | zámku | 7 / 14 | 0 |
| báť sa | bojím | 15 / 30 | 0 |
| brať | beriem | 15 / 30 | 0 |

All eleven requested spellings appeared. Six requests had a lemma/form occurrence in 1,060 sentences. Two early som hits share a sentence. Treat token, context, sense, and distinct acoustic realization counts separately. All six pod tokens have instrumental analysis, including figurative government and authors writing about historical or technical topics. A literal spatial example concerns radioactive dust beneath a cover. Attestation clears only the occurrence gate. The subsequent Kaikki pilot found zero requested spellings in examples attached to the matched headwords. This comparison does not cover the restricted editorial portal. [Counts and limitations](#section-5)

For rúk the dictionary tag SSfp2 and four UD noun tokens agree on feminine plural genitive. The Haskell probe maps that tag explicitly and preserves unknown input. For odmietol the morphology dump supplies six tags while the treebank participle omits grammatical person. Do not infer person from the isolated participle. For všetky nine tags share the spelling. For už the treebank even has a PART occurrence with unspecified features. Keep source tag, normalized features, POS, occurrence, sense and unresolved fields distinct. No independent exhaustive inventory or adjudication of defective cells was available. The table measures retrieval, not paradigm recall or correctness. Analytic future and reflexives require spans, syntactic constraints, and independent inventory review.

### C and D · Does replacing one token preserve the contrast?

Trial generation uses two deliberately selected published anchors, three alternatives each. Run contrasts.py to recover the original context via its locator and print each mutation. The question and alternatives were authored during the pilot. The source selection favors identifiable cases and cannot estimate general language-wide success.

| Target | Alternatives and provisional linguistic judgments |
|---|---|
| odmietol | poprel preserves the question's negative stance answer. priznal leaves a questionable collocation and a tension with the remaining clause about defending oneself. preskúmal leaves stance unknown. No candidate gives a clear, changed, supported answer. |
| pod | nad preserves instrumental agreement and changes the answer from the cover to the dust. za preserves instrumental agreement but leaves relative height unknown. na requires local-case agreement changes to adjective and noun. |

Six of six changed exactly one anchor token. One of six also produced an apparently grammatical, answer-changing contrast, or one of two anchors with a surviving candidate. These are author judgments, zero independent acceptances. The surviving anchor has specialist vocabulary, a height question with high chance success and a possible real-world plausibility cue. Counterfactual success alone does not make it a good conversational exercise.

Placement trial designs using original synthetic contexts follow. Review against the intended competence. None supplies published provenance.

| Placement | S / Q / A | Probe |
|---|---|---|
| S | Balík leží pod policou. / Čo je vyššie? / Polica. | Replace pod with nad and answer Balík. Real-world plausibility may favor the original. |
| Q | Lucia prišla ráno a Peter večer. / Kto prišiel skôr? / Lucia. | Reverse skôr to neskôr. Rotate the order of names across contexts. |
| A | Požičanú knihu dala Lea späť majiteľovi. / Čo s ňou urobila? / Vrátila ju. | Dala ju späť is a valid semantic answer. Only the model answer contains the proposed retrieval target. |
| Mixed | Čaj je už hotový. / Je už hotový? / Áno. | Fluent repetition and a fixed affirmative response make this unsuitable as evidence about už. |
| Control | Balík leží nad policou. / Čo je vyššie? / Balík. | Useful paired control for pod. Same voice, distribution and order matter across the pack. |

### E · What can a validator establish?

validation.py applies three transparent development signals to all 13 supplied fixture families. Five raised a signal and eight received no signal. Identical answers flag I-03. Exact lemma spelling flags I-08. Simple binary-answer detection also raises a signal for I-05 and I-09 without explaining why their answers are unsupported. It misses I-02 redundancy and I-04 government. A root matcher can flag echoes across inflection but can falsely penalize legitimate grammatical targets. Add morphology as a candidate-set check, then compare semantic answer sets under masking and real counterfactuals. Order and prosodic cues require family-level reviews.

heldout.tsv contains five new families across seven rows, including a valid paraphrase opportunity, an unsupported duration, a naturalness challenge and noun number with possible numeral leakage. Reserve them for independent gate judgments. For each item ask the reviewer to give possible answers before seeing the proposed answer, identify the targeted competence, mask the occurrence, assess plausibility and give pass/fail/uncertain per relevant gate with reasons. For repeated families randomize variant order. Score a false acceptance over reviewed failures and a false rejection over reviewed passes, also report abstention over each class and raw denominators. Keep related contexts together and report family-level uncertainty. Small samples cannot justify a release threshold.

No named Slovak reviewer, adjudicated labels, authorized hosted inference or verified installed local text model was available for this run. Thus no measured false acceptance, false rejection, provider ranking, model agreement, or learning outcome. In a provider trial, give generator and judge separate versioned instructions, preserve exact request/response and model metadata where permitted, withhold fixture labels and ask for counterexamples and alternate answers. Compare deterministic-only, morphology-assisted, model-only and combined verdicts blind on identical families. The model can propose a diagnosis, never promote its own generation solely by agreement. Learner mastery would require fresh contexts and observed learner responses.

<a id="section-4"></a>

## Languages, architecture, costs and performance

### Decision framework

Mandatory gates are lawful source processing, faithful UTF-8 and provenance, explicit coverage gaps, supported GNU/Linux deployment, recoverable state and evidence for R-01–10. A failed gate blocks that use regardless of cost or language preference. After gates, compare correctness, reliability, security, complexity, testability, reproducibility, dependency sustainability, portability, operational effort and owner familiarity. Rankings below are engineering judgments. Under a static-domain-model preference Haskell leads. If rapid NLP library integration dominates, Python leads. If memory or startup ceilings become binding, measure the native candidates on that workload. Numerical scores would imply precision the experiments cannot support.

| Candidate | Observed integration | Strengths and liabilities |
|---|---|---|
| Haskell, GHC 9.4.8 | Parsed the four rúk occurrences, decoded SSfp2, retained an unknown tag, invoked SQLite and Slovak phonemization, tested a process timeout. Loopback HTTP replay accepted an uncertain verdict and rejected a malformed schema. | Sum types and pure transformations suit linguistic uncertainty and lifecycle transitions. QuickCheck properties suit tag round trips, invariant anchor spans and idempotent replay. Cabal and pinned binaries can reproduce the shell. Raw provider payloads still need runtime decoding. No FFI needed in this pilot. |
| Python 3.13.5 | Streamed XZ and JSONL, read CoNLL-U, used SQLite, encoded PCM, ran inference through a CLI. | Lowest research friction and broad NLP/AI support. Unicode, standard SQLite and subprocess support kept the pilot small. Type hints require a checker and boundary validation. Native wheels complicate packaging. |
| Rust 1.87 | Compiled UTF-8 occurrence probe, found four matching tokens. | Enums and Result can make uncertainty explicit. Cargo, serde, property tests and a native executable fit local delivery. Ownership and native dependency packaging add development effort. No measured bottleneck favors a rewrite. |
| Scala 3.5.1 | Offline cached compiler ran the equivalent four-hit test. | Sealed types, pattern matching and JVM libraries support the same model, JDBC, HTTP and process integration. ScalaCheck supports property tests. JVM provisioning and build caches add deployment cost for one user. |

Database and TTS integration need a typed result, exit status, bounded timeout and a versioned interchange contract. Specialized NLP, encoding and inference can remain external processes. Use structured arguments and UTF-8 I/O. Test malformed, empty, ambiguous and interrupted outputs. The pilot exercised unequal scopes across languages, so it cannot support a speed ranking. [GHC](https://www.haskell.org/ghc/) · [Python library](https://docs.python.org/3/library/) · [Rust](https://doc.rust-lang.org/std/) · [Scala](https://docs.scala-lang.org/scala3/reference/)

### Proposed architecture

A local modular monolith with a functional core can model target sense, grammatical feature bundle, surface realization and acoustic identity separately. Keep source spans and raw tags alongside interpretations. Data-oriented ledgers can join an approved inventory with occurrences and report missing, inapplicable, ambiguous and uncovered cells. The smallest useful hexagonal boundaries are source lookup, provider invocation, persistence and audio generation. Use domain-driven vocabulary without decomposing into distributed services. A replayable pipeline can checkpoint source retrieval, generation, deterministic checks, semantic review, rendering and listening review independently.

A draft candidate progresses to checked, then rejected, awaiting review or eligible for rendering. Audio review precedes promotion. Preserve failed candidates and reports by gate and family. Cache by input, source version and location, sense/form, prompt, model/configuration, validation rubric, voice and encoder settings. Record source rights and derivative relationships. Handle source and model text as untrusted data. Keep keys outside manifests, constrain external destinations and avoid uploading restricted text. Record actual output where lawful because version pinning alone cannot reproduce remote sampling.

Flat manifests are easy to inspect and export. SQLite is preferable for transactional work queues and provenance joins if the application reaches that scale. recovery.py duplicated an 11-record batch and killed a writer before commit. SQLite retained exactly 11 records. An atomic snapshot rewrite deduplicated the same batch. SQLite used 12,288 bytes and the flat snapshot 3,802 bytes. One initial/repeat pair measured 30.1/0.51 ms and 2.13/2.54 ms respectively. No power-loss or concurrent-file/DB guarantee follows. Render to temporary paths, verify decoded output, atomically promote and reconcile orphaned files on restart. A local CLI needs no vector store, network database or distributed queue for the demonstrated work.

### Cost and performance

Observed direct service spend €0. Two successive streaming source scans took 26.52 and 26.55 seconds, peak child RSS approximately 80,436 KiB on a Ryzen 7 5700U. Cache parsed or indexed results per dataset hash. Synthetic eSpeak samples lasted 8.012 and 7.205 seconds and occupied 64,826 and 58,348 bytes. Wall time including encoding and decoding was 4.57 and 4.55 seconds respectively. At those durations 100 exercises would occupy about 5.8–6.5 MB. These single-machine timings include startup and filesystem effects.

For an attempted family record shared retrieval, generation, validation, review, retries and accepted audio. For metered calls multiply actual input/output tokens or synthesized characters by dated rates. At stationary independent pass probability p, expected candidate-stage cost per acceptance is (generation + validation + review)/p. At 50% yield that factor is two, at 10% it is ten. Audio rendered only on acceptance adds its own cost once. A k-attempt cap leaves probability (1-p)^k of a gap under those assumptions. Systematic government or source failures violate independence. Sum costs across approved form/sense and placement cells, deduplicate eligible cached artifacts and report unfilled cells. Zero adjudicated acceptances means the observed cost per accepted family and full-paradigm cost are undefined. Human minutes and paid-model prices were not measured.

<a id="section-5"></a>

## Dictionary and speech synthesis experiments

The downloaded Slovak Kaikki JSONL occupied 57,679,634 bytes. Searching nine matching headword records for the eleven diagnostics found 15 sense examples. None contained its requested exact spelling as a token. Two requested lemmas had no matching headword. The UD dev split therefore added occurrence evidence for six requests. Neither token matching nor an example field establishes a reviewed sense match or a right to adapt a third-party quotation. This small sample only measures examples attached to matching headwords in this particular extraction. See the [counts](../experiments/feasibility/dictionary-counts.txt) and [publisher's extraction notes](https://kaikki.org/dictionary/Slovak/index.html).

The isolated Piper 1.9.2 runtime with ONNX Runtime 1.32.0 loaded sk_SK-lili-medium locally. The runtime occupied 180 MiB on disk and the single-speaker model approximately 61 MiB. Its card specifies 22,050 Hz and identifies a CC0 dataset and an English base-model lineage. Verify engine, model and output terms independently before distribution. The baseline eSpeak NG 1.52.0 exposes one Slovak base voice and variable speed. Azure lists ViktoriaNeural and LukasNeural as remote alternatives. No remote TTS account, pricing tier or upload was tested. [Piper model card](https://huggingface.co/rhasspy/piper-voices/blob/6f75de497640247e030d7607ac2a5fe335b6f8e9/sk/sk_SK/lili/medium/MODEL_CARD) · [eSpeak NG](https://github.com/espeak-ng/espeak-ng) · [Azure voice catalog](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support)

Synthetic V-L01 was rendered with length scale 1 and three separate Piper process starts, then FFmpeg encoded and decoded the assembled exercise. The decoded file contained 6.959 seconds, including the inserted three-second response interval, and occupied 56,467 bytes. The decode-length, quiet pause and non-silent answer checks passed. Elapsed time including model startup, encoding and decoding was 27.93 s. ONNX Runtime warned that it could not persist a telemetry device ID. No listening scores were collected. For blind listening, shuffle neural and baseline samples, hear each before seeing the transcript, answer during the pause, then record pronunciation, vowel length, stress, question contour, intelligibility, pace and accidental emphasis. Technical playback success alone cannot establish AC-14.

### Replay

Run from the repository root. Inputs and runtime are temporary. Piper synthesis may vary between renders. Compare structure and listening judgments, preserving the tested MP3 for review.

```sh
curl -fL https://kaikki.org/dictionary/Slovak/kaikki.org-dictionary-Slovak.jsonl -o /tmp/vocab-kaikki.jsonl
uv venv /tmp/vocab-piper-env
uv pip install --python /tmp/vocab-piper-env/bin/python piper-tts==1.9.2 onnxruntime==1.32.0 numpy==2.5.5
base=https://huggingface.co/rhasspy/piper-voices/resolve/6f75de497640247e030d7607ac2a5fe335b6f8e9/sk/sk_SK/lili/medium
for f in sk_SK-lili-medium.onnx sk_SK-lili-medium.onnx.json; do curl -fL "$base/$f" -o "/tmp/$f"; done
sha256sum /tmp/vocab-kaikki.jsonl /tmp/sk_SK-lili-medium.onnx /tmp/sk_SK-lili-medium.onnx.json
python3 experiments/feasibility/dictionary.py /tmp/vocab-kaikki.jsonl
python3 experiments/feasibility/render.py 1 /tmp/vocab-lili.mp3 /tmp/vocab-piper-env/bin/piper /tmp/sk_SK-lili-medium.onnx
python3 experiments/feasibility/replay_ai.py
```

Expected SHA-256 in command order:

```
3bdaf508a2ba385e629316c49905bf3f533af9361a5a90e6ae3dd802e69bb805
5e157712483b66d99289e663ca5728bceb4b4e48d84d837c58796b2f9690de16
3dd2ed090b681d8ddd9117c8413d9c8a5b56e6845b7bdcae8e2269447917e464
```

<a id="section-6"></a>

## Final evidence and outstanding decisions

**Technical assembly is feasible on one GNU/Linux machine. Exhaustive, independently validated conversational coverage remains unresolved.** The decision is to defer production implementation. A local Haskell core, a local morphology index, traceable corpus occurrences, SQLite checkpoints and a replaceable offline speech executable are the strongest candidates for an owner-approved slice. Python with the same contracts is a practical alternative. Selecting a generation provider or promising exhaustive coverage would exceed the evidence.

### Final experiments

The additional coverage experiment uses the fixed eleven-lemma list, every distinct surface associated with each lemma in the 2015 morphology dump, and every token of the r2.15 UD development split. It asks whether fetching the whole lexicon solves sentence acquisition. Of 153 lemma–surface pairs, 24 occurred at least once. For ruka, two of nine surfaces occurred. For pekný, zero of 37 occurred. All 129 missing pairs are individually listed. Different senses or grammatical analyses sharing a spelling count once within a lemma. A hit may have the wrong sense or register. The reference population is the selected dictionary and split, so these proportions cannot estimate coverage in Slovak generally. [Cell ledger](../experiments/feasibility/surface-coverage.tsv)

A second experiment reconstructs the spatial family from the pinned treebank checksum, sentence ID, token and exact character span. It emits two S/Q/A records with the original source and substitution, form features, origin and review state. The comparative question requests the upper object. The intended answer changes from the cover to the dust. The candidate remains under review because register, background plausibility, binary guessing and source attribution all matter. A renderer's technical success on a separate synthetic fixture does not promote this sourced candidate. [Family replay](../experiments/feasibility/trace_family.py)

The morphology-assisted development probe checks whether the observed noun case is licensed by the preceding preposition in I-04. A nonempty intersection is necessary for this controlled construction, but cannot establish the intended sense. This narrowly scoped rule uses the actual dictionary and never saw held-out judgments. Compare its output with the original structural signals, which missed I-04. [Dictionary case probe](../experiments/feasibility/government.py) · [Observed outcomes](../experiments/feasibility/government.txt)

### A–H decision ledger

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

### Review procedure and stopping condition

For audio use the three files below in shuffled order. A listener should transcribe S and Q without the transcript, answer during the pause, then hear the model answer. Record misunderstood words, short/long vowel errors, stress, contour, pace, answer onset and unintended emphasis. Record each judgment by sample, device and listener. Sample C is the neural output saved from the verified temporary render. All three use the same synthetic item. Vary text and speakers in a subsequent evaluation.

For text, give a Slovak reviewer only the statements and questions first. Record acceptable answers, then reveal the candidate answer. Request pass/fail/uncertain for each relevant gate, with reason and competence. Mask the target, compare variants and identify clues. Freeze the family split before revealing verdicts to validator developers. Resolve disagreements by recording both readings and an adjudicated outcome. Review time and unresolved labels contribute to the cost ledger. No person was designated and no ratings were received. Separate evidence from learners on fresh contexts is required to assess actual comprehension.

[Listening sample A](../experiments/feasibility/listen-A.mp3) · [Listening sample B](../experiments/feasibility/listen-B.mp3) · [Listening sample C](../experiments/feasibility/listen-C.mp3) · [Held-out families](../experiments/feasibility/heldout.tsv)

The remaining owner decisions concern the inventory and exception policy, permitted sources and external processing, promotion thresholds, review assignment, voice and pause suitability, and whether the demonstrated yield warrants a production slice. Both ADRs remain proposed. [Local core](#section-7) · [Source and validation](#section-8)

<a id="section-7"></a>

## Proposed ADR 001 — Local typed core

Status **proposed**. Owner: product owner. Date: 2026-12-25. Relates to R-01–10 and Q-20/21.

Prefer a Haskell modular monolith, pure domain logic and local process adapters for a future approved slice. The probe exercised Slovak decoding, process errors, local audio and an HTTP replay. Python has lower NLP integration friction. Rust offers native resource control and Scala offers strong JVM integration. Local SQLite checkpoints can simplify retries if the workflow outgrows flat manifests. A transaction does not cover remote calls or audio files. Revisit after measuring a reviewed family end to end. [Evidence](#section-4)

<a id="section-8"></a>

## Proposed ADR 002 — Source and validation evidence

Status **proposed**. Owner: product owner. Date: 2026-12-25. Relates to R-02/06/07/09 and Q-01–08.

For research combine an academic morphology inventory with independently located published occurrences. Preserve rights, immutable spans, attempted substitutions and gate-specific uncertainty. Dictionary-only and corpus-only approaches each leave distinct gaps. Rejecting or routing uncertain candidates costs review time but avoids premature promotion. AI verdicts can supply counterexamples. Independent review is necessary for accuracy estimates. Revisit when source permission, sense inventory and review thresholds are settled. [Evidence](#section-3)

<a id="section-9"></a>

## Reproduction instructions

Run from the repository root on UTF-8 GNU/Linux. The upstream research inputs belong to the Slovak National Corpus and UD Slovak-SNK contributors respectively. Keep the inputs local. The UD release and any adaptations carry CC BY-SA 4.0. The contrast generator prints exploratory substitutions in published sentences, marking each by source ID and change. Retain author credits and license with any permitted export. Consult the upstream repository README and license for full credits.

```sh
curl -fL https://korpus.sk/wp-content/uploads/uploaded/documents/databases/morfologicka_databaza/ma-2015-02-05.txt.xz -o /tmp/vocab-ma.xz
curl -fL https://raw.githubusercontent.com/UniversalDependencies/UD_Slovak-SNK/r2.15/sk_snk-ud-dev.conllu -o /tmp/vocab-ud215.conllu
sha256sum /tmp/vocab-ma.xz /tmp/vocab-ud215.conllu
cd experiments/feasibility
python3 coverage.py /tmp/vocab-ma.xz /tmp/vocab-ud215.conllu > /tmp/vocab-coverage.jsonl
diff coverage.jsonl /tmp/vocab-coverage.jsonl
python3 contrasts.py /tmp/vocab-ud215.conllu
python3 validation.py | diff signals.txt -
python3 recovery.py
runghc Probe.hs /tmp/vocab-ud215.conllu
rustc probe.rs -o /tmp/vocab-rs && /tmp/vocab-rs /tmp/vocab-ud215.conllu
scala-cli --power run --offline --server=false --scala 3.5.1 --workspace /tmp/vocab-scala Probe.scala -- /tmp/vocab-ud215.conllu
python3 render.py 145 /tmp/vocab-A.mp3
python3 render.py 170 /tmp/vocab-B.mp3
```

Expected input hashes in command order are 1367796465abb0262019fb2c112d33ed45584efd3e8fc989a93dbd4efb388753 and f3b4d37ac0c4baf08758aaa590f914c9dfbe3afbaa55b1a46c20caf52e11c2d4. A different hash requires a new results record. Scala offline mode requires the cached compiler and JVM. Local versions were GHC 9.4.8, process 1.6.18.0, Python 3.13.5, rustc 1.87.0, Scala CLI 1.5.4, SQLite CLI 3.46.1, eSpeak NG 1.52.0 and FFmpeg 7.1.6 on x86-64 Ryzen 7 5700U. Review heldout.tsv separately from development. Group variants before splitting. Keep held-out feedback out of prompt development and retire families after inspecting their evaluation errors.

### Closeout probes

Run from experiments/feasibility after checking the two input hashes above. The surface ledger counts lemma–surface pairs across every morphological row, independent of sense. The I-04 case probe covers adjacent preposition/noun pairs only. Family replay prints local source text and marked adaptations from UD Slovak-SNK r2.15, CC BY-SA 4.0. Published authorship and contributor information are in that release. These are review candidates.

```sh
python3 surface_coverage.py /tmp/vocab-ma.xz /tmp/vocab-ud215.conllu | diff surface-coverage.tsv -
python3 government.py /tmp/vocab-ma.xz | diff government.txt -
python3 trace_family.py /tmp/vocab-ud215.conllu
```

**Update 2026-12-28: current paths.** The source data now lives in the checkout's `data/` directory, fetched and checksum-verified with `builder/source_data.py fetch`. Run the snippet in [`builder/README.md` § Replaying older experiments](../builder/README.md#replaying-older-experiments) first; it recreates the `/tmp` links to `data/` and points `/tmp/vocab-piper-env` at the image's Python and `piper` command. Do not run this block's download and environment-creation commands (`curl ... -o /tmp/...`, `uv venv`, `uv pip install`) that target the linked names: in the Replay block, the Kaikki `curl` download to `/tmp/vocab-kaikki.jsonl`, the Lili `curl` loop to `/tmp/$f`, `uv venv /tmp/vocab-piper-env` and `uv pip install --python /tmp/vocab-piper-env/bin/python ...`; in the Reproduction instructions, the morphology `curl` download to `/tmp/vocab-ma.xz` and the UD `curl` download to `/tmp/vocab-ud215.conllu`. A download would write unverified bytes through the link into `data/`, and the `uv` commands would rebuild the retired Piper environment by hand. Run the remaining commands unchanged, from their documented directories. Other `/tmp` inputs and the output directories in this file keep their historical meaning; the text above records the commands as they were run.
