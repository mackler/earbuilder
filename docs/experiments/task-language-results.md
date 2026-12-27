# Task language and diagnostic progression

## Reproduction

At revision `35ff402`, the authentic dressing control and the first dressing pair shared `0770de4b26611c866db1.png`. Run the following at the repository root to compare their references.

```sh
git show 35ff402:builder/demo/listening-paths/sequences.json | python3 -c 'import json,sys; g=json.load(sys.stdin)[0]["groups"][1]; print(g["control"],g["pairs"][0]["image"])'
```

The source sentence supplied a clothing verb. The author supplied an elaborate question about an arrow, an unrelated question about sleeves and an image depicting a change of clothing. The model reviewer could answer the sleeves question from ordinary knowledge. The learner reported a different reading when looking at the occupied stand. Preparation covered the source sentence, and progress depended on the unrelated trial. These failures involved construction, question wording, illustration, distractor selection, task instruction, preparation, validation and scoring. [Original investigation](coat-hook-strategy-report.md)

## What the pilot tests

The three published target sentences and their shorter preparation steps are retained. The authentic dressing question fell from eleven Slovak words to five (*Robí to človek na obrázku?*). The shorter question alone proved insufficient. The player now gives the referent in the task direction and rehearses the Slovak question separately. The position task explicitly explains what the dot and board stand for. A picture depicting endpoints can establish the direction of a change; movement between those endpoints remains inferred. No trial asks the learner to identify the manner of motion.

Each coat group crosses two colours, two directions and two lexical alternatives (eight scored lexical trials). Four target-free colour trials cross the same two colours and directions. A direction-only guesser must give the same answer twice for a given direction and gets at most two of the four colour trials right. The two lexical alternatives also require opposite answers on an identical image. The board and factory groups retain general filler controls. Those fillers provide variety; no specific adversarial capability is claimed for them.

Target, question and task practice have separate state. A successful check for a reusable instruction is remembered across groups in the same deck. A learner can bypass it or revisit it with assistance. The learner reports the source of difficulty. Question, task and visual difficulties lead back to their own preparation. An uncertain cause remains unclassified. A reported word-recognition problem on a target-free trial cannot diagnose the target. Answer production and time pressure can prompt adjustment of the response interval. Learner reports and task checks are observations, not independent diagnoses.

## Inventory and linguistic evidence

The [task inventory](../../builder/scaffold/tasks.py) records wording, meaning, construction, task, possible ambiguity, alternatives and practice checks. The bundle maps each practice phrase to its recordings. The four lessons cover successive states, simultaneous alternatives, a colour property and proposition confirmation. Other visual task types are represented for authoring; the pilot does not supply learner evidence for every type.

We searched the local UD Slovak-SNK r2.15 training text. Sentence `rozpravky:kd16:kd16-p8s3` attests *Čo sa stalo?*, an alternative for asking about events. Sentence `psiakoza:Psia-koza-118:Psia_koza_118-p4s9` attests *Je to pravda* as a declarative construction. An attested declarative does not verify the intonation of the corresponding spoken question. The inventory labels below are authored teaching material. Neither exact corpus attestation nor independent pronunciation review has been established for every prompt. [UD edition](https://github.com/UniversalDependencies/UD_Slovak-SNK/tree/r2.15)

## Blind review

A model reviewer inspected the eight images separately and then answered 49 distinct prompts. It passed 25 and requested revision of 24. Sixteen dressing prompts left the reference of *to* unclear. Eight position prompts referred to real-world entities absent from the diagram. The source sentences and brief Slovak questions were retained, and the English task directions were revised. A second blind reviewer saw the directions, pictures and Slovak prompts. It passed all 36 visual lexical combinations and four colour controls. It described the red coat as rust-red, close to orange-brown. These counts concern distinct stimuli, some reused between groups. They measure model review, not learner comprehension or colour accessibility.

[Initial packet](../../builder/scaffold/evidence/task-blind.json) · [Initial judgments](../../builder/scaffold/evidence/task-blind-verdict.json) · [Grounded judgments](../../builder/scaffold/evidence/task-grounded-verdict.json) · [Colour judgments](../../builder/scaffold/evidence/task-property-verdict.json)

To rebuild the receipts from saved answers, run `PYTHONPATH=builder python3 builder/scaffold/bind_reviews.py`. The binder checks every stimulus, answer and recorded verdict. A revision verdict or missing evidence cannot produce an accepted receipt. Run `make -C builder test` and `python3 builder/scaffold/browser_smoke.py` to check the packaged player. The next evaluation should ask Slovak-speaking learners to explain the task before answering, record their selected evidence and compare performance with and without preparation.

## Speech timing

The Slovak voice now produces both slow modes from one synthesis pass. Piper exposes the number of samples assigned to each phoneme by its duration model. The renderer inserts 90 milliseconds of silence at the space phonemes for Word by word, and encodes the original connected utterance for Slow. Where the phonemizer joins written words, the renderer requests explicit word boundaries before synthesizing the connected utterance. Isolated words share the same MP3. FFmpeg performs encoding at the speaker’s native sample rate.

In a paired WAV check, *čo si máš obliecť* took 2.101 s and 2.371 s; *v roku 1880* took 3.204 s and 3.384 s. Removing three and two breaks respectively recovered matching speech samples. Separate MP3 encodes may round durations to frame boundaries. The release test uses a 28 ms tolerance across the full manifest. The experiment has no independent listener rating for pause placement or naturalness.
