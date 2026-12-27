# Why the coat-hook control confused a listener

**Reproduction.** In the Getting dressed path, enter a listening group and continue until the shuffled control trial. At revision `35ff402`, the statement was *Pozri sa na vešiak.* (“Look at the coat stand/hanger.”) The question was *Má vešiak rukávy?* (“Does the stand have sleeves?”). The recorded answer was *Nie.* The learner reported that their answer depended on which picture they inspected.

## How the item got into the deck

1. The published Aladdin sentence concerns being told where to go and what to wear. Its source locator is `rozpravky:aladin46:aladin46-p12s2`. The coat stand, arrow and sleeves question were authored for the demo. They do not come from that source.
2. The scene generator draws the same person, stand and coat twice. On one panel the coat covers part of the stand. On the other it is on the person. For the four lexical trials, the arrow orders the two states and its direction relative to the garment movement determines whether the illustration matches *obliecť* or *vyzliecť*. [Scene drawing](../../builder/scaffold/scenes.py)
3. The group constructor adds a fifth, target-free control. It hard-codes the three Slovak utterances above and takes the image from the first lexical pair via `image=pairs[0]['image']`. All three coat groups use this rule. No retrieval or language model selected this picture for this question. [Group constructor](../../builder/scaffold/examples.py)
4. The packager preserves the control image and key, then the player shuffles it among the lexical trials. The deterministic checks establish properties such as trial diversity and availability of a target-free control. They do not test where a listener will look. [Packager](../../builder/scaffold/package.py) · [Player](../../builder/scaffold/player.js)
5. An independent model recovered the intended key and explicitly reasoned that the sleeves belong to the coat. That is evidence for an object-knowledge reading. A separate visual review described the right-pointing arrow but flagged the unseen movement between the endpoints. Neither review asked a learner to identify the referent unaided. [Visual review](../../builder/scaffold/evidence/visual-review.json) [Recorded verdicts](../../builder/scaffold/evidence/initial-verdicts.json)

## Where the ambiguity enters

The lexical trials teach the listener to compare panels. The control silently changes the task to identifying an intrinsic property of one object. A listener following “look at the stand” can reasonably inspect what is hanging there. Visible sleeves then depend on the panel. A listener classifying the stand itself can answer without inspecting either picture. The original key captures only the second reading. An incorrect or unsure response on this trial cannot diagnose a failure to understand the dressing verb. Since the progression policy includes the control, this design can affect advancement.

The authentic lexical question creates a separate difficulty. *Ukazuje šípka tú činnosť, o ktorej sa hovorí pri výbere oblečenia?* asks whether the arrow shows the action discussed when choosing clothes. The original preparation rehearsed the source statement but did not rehearse the arrow, action, relative clause or clothing-choice phrase. A listener could understand the dressing verb and still be unable to interpret the task.

## Immediate changes and proposed strategy checks

The revised player keeps the paired stills visible, gives the reading direction for action trials and identifies the stand itself as the referent on the control. Authentic and transfer coat groups introduce the arrow question in short spoken chunks with English meanings before the full question. These presentation changes have not undergone learner validation. The explicit referent cue can itself identify a control trial.

For the next generation experiment:

- Give each item an explicit visual task: compare simultaneous alternatives, read successive states, or inspect a single object. Select a control's visual from its own evidence needs. If ordinary knowledge fully determines the answer, test an audio-only version.
- In blind review, ask for the answer, the object or transition used, and whether using each panel separately changes the answer. Record divergent plausible readings even when reviewers agree on the key.
- Try this replacement candidate on a **single** picture: “Pozri sa na vešiak. Visí na ňom kabát?” (“Look at the stand. Is a coat hanging on it?”). Counterbalance occupied and empty stands. Check that display type does not reveal the key or distinguish all controls. This candidate requires fresh review.
- Inventory the language of the question separately from the statement. Teach reusable task language before assessment without revealing a particular trial’s answer. Compare comprehension of the instructions and of the target independently.
- Retain this case as a negative fixture: a stable answer key plus a verified image filename is insufficient evidence that a listener can ground the question. Seek a blind Slovak-speaking learner review before treating this control as progression evidence.
