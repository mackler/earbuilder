# Experimental Slovak Vocabulary Builder milestone

**The owner can now take a selected word from a local morphological inventory through agent-assisted group construction, independent evaluation, listening and personal progress recording.** Two groups exercised that path with real corpus sentences. One required a semantic repair after every intended answer had already been recovered. This is evidence for keeping unaided answer elicitation and validity adjudication separate.

[Start listening, audio only](../../builder/demo/clinical-deck/index.html) · [Mixed audio and picture deck](../../builder/demo/mixed-deck/index.html) · [Enter a new word or record a response](../../builder/README.md)

## What happened in the application

| Observation | Clinical group | Vehicle group |
|---|---|---|
| Target and source | *noha*, *nôh*, genitive plural SSfp2; UD Slovak-SNK r2.15 dev, sme:1362:.e. | *auto*, *auta*, genitive singular SSns2; same release, wikipedia:bush-002:bush_002-p1s2 |
| Inventory | Nine surface spellings, 14 raw cells | Ten surface spellings, 14 raw cells |
| Construction | S1, legs versus arms, patient assignment and fact order varied independently | S2, car versus bus, eight combinations of shirt assignment, side and vehicle paint |
| New control | The waiting-room question reuses patient names and makes first mention wrong | Same picture, a different question requires comparing shirts |
| Invalid draft | Constant semantic key; rejected at submission | Constant semantic key; rejected at submission |
| Independent evaluation | All 9 items and group passed after blind answers | First frozen revision received 16 item failures and one control pass. A new frozen revision passed all 17 items with a different evaluator |
| Deck | 9 shuffled audio clips | Combined with clinical group in 26-clip deck with pictures |
| Target coverage | One provisionally reviewed lexical cell out of 14 | One provisionally reviewed lexical cell out of 14 |

The examples adapt earlier research families. Clinical contexts now state that both patients underwent surgery. The vehicle reviewer correctly distinguished being detained from being arrested. The first revision assumed the stronger claim. In the repair both arrests and their reason are stated; both drivers satisfy the shared premise, so hearing the vehicle noun still matters. The original failed decision is present in the revision history. None of these examples demonstrates autonomous construction for unseen words.

The clinical first-mention solver got four items right and five wrong. Last mention got five right and four wrong. On a subsequent audit with the first-learned-sound solver, a memorized mapping worked four times, failed four times and abstained on the unrelated control. The fixed-question lookup remained ambiguous on eight clinical items and determined the control. The vehicle control supplies a different answer on a reused image. A control isn't credited as defeating an arbitrary solver merely by being present. Exact string and shared-prefix probes have linguistic limitations; see the per-item predictions with the `audit` command. Understanding a noun and using it to select the correct person is the intended lexical success.

## What is integrated

The typed Haskell core reuses the walking skeleton's Unicode occurrence replacement. It validates pairs and groups, executes partial solvers and adjudicates independent reviews. A Python shell manages local file interchange, permissions-sensitive manual source entry, corpus and lexical data access, persisted revision history, progress and media. A selected catalogue ID and free-text semantic rationale guide the intelligent author. The new CLI accepts arbitrary selected lemmas and can explicitly stop a request without an accepted exercise. The local Kaikki adapter retrieved three senses for *noha*; the app keeps their IDs and glosses separate from UD evidence and accepted senses.

The existing research-only hardcoded three-word generator was unsuitable as the application entry point. The archive's provisional model verdicts were also unsuitable as automatic approvals. New context-specific proposals, corresponding blind answers and subsequent judgments are persisted in the [worked example store](../../builder/demo/seed/state.json). The model is identified by recorded context rather than an independently authenticated external identity.

The existing local Piper batch adapter and FFmpeg signal-level renderer were reused. Fourteen distinct spoken triples served 35 exported clips across both decks. The renderer decoded each new MP3, checked utterance alignment and inspected the pause and post-pause audio. Identical spoken prompts can be reused with different scenes. Learner filenames and picture descriptions carry no answer labels. Private keys and source commentary remain outside the player.

## Validation and limits

The release check is `make -C builder test`. It builds the Haskell executable and runs pure domain and adjudication tests plus public CLI regressions. These cover exact words and extra edits, shared answers, absent provenance, known adjective disagreement against loaded tags, grammatical-only claims, incomplete context crossings, lexical repetition, visible filename leakage, mandatory visual input, control purpose, group mitigation and unresolved predictions. The review test rejects premature disclosure and same-identity final evaluation. It also verifies revision linkage and persistence of an invalid predecessor. The shipped-deck test initializes a fresh personal store, checks anonymous clip and image paths, and records unassessed observations through the CLI without altering example progress. The temporary learning responses exercise storage only.

During implementation a first synthesis launch selected the isolated Piper Python for the application itself and failed because that environment lacked Pillow. The documented invocation uses system Python for the application and the isolated runtime for the adapter. No dependency was permanently installed and no paid provider was required.

No independent Slovak human review, actual learner test, calibrated semantic scoring or complete sense-specific paradigm is claimed. Grammatical exceptions require a stated justification. No example here claims joint comprehension. S7 productive elicitation and multidimensional S8 authoring remain research-led rather than automatic workflows. The local database is a locked JSON manifest; long renders serialize access. Direct institutional dictionary and broadcaster connectors, full analytic-form enumeration, automatic agreement and government checking in unrestricted text, speech recognition, adaptive scheduling and provider APIs remain future work. The intended next observation is the owner's experience hearing the two groups and trying a third word through the documented authoring interface.
