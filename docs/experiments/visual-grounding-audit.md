# Listening-player visual audit

The learner identified a genuine scope error. *Stále by ti hovorili* means “they would keep telling you.” Someone can receive that advice without acting on it, or take off a coat without receiving any advice. *Robí to človek na obrázku?* leaves open whether *to* means speaking, going somewhere, choosing clothes or changing clothes. Neither a yes nor a no follows from the combination. The earlier blind model verdict does not settle that question.

The table covers both visual listening paths and every visual item type in the shipped mixed deck. Rows group colour swaps, reversed positions and original/foil trials with identical evidence requirements.

| Exercise and disposition | What the learner is asked | What the image establishes | What the speech establishes | Contribution of the target |
|---|---|---|---|---|
| Dressing, revised practice, two colours × two phrases | Select the complete sequence illustrating the action named in *čo si máš obliecť / vyzliecť*. | The coat moves from stand to wearer, or wearer to stand, across two endpoints. | The phrase names an intended action and leaves the garment unspecified. | The verb determines the direction. Both options contain the same person, coat and arrow. |
| Dressing, former short / published / transfer assessments, retired | Judge whether the person “does it.” | Only the garment's change of location. | An obligation, hypothetical repeated advice, or uncertainty about what to wear. None asserts performance. | Recognizing the verb cannot resolve the pronoun or establish the complete proposition. The published originals remain available for listening. |
| Coat colour and earlier coat-hook control, retired | Judge redness or whether the stand has sleeves. | Coat colour persists; whether the stand is occluded varies. | Directs attention or names a property. | Neither requires the dressing verb. No advancement gate uses either. |
| Relative position, revised practice, two phrases | Select the picture matching *Bodka je pod/nad doskou.* | The dot is below or above the board. | The synthetic sentence asserts the relation between those very entities. | Only the preposition changes the answer. Either image may appear first. |
| Relative position, former published and transfer assessments, retired | Choose a left/right panel that “matches.” | A schematic dot and bar; neither material, quantity nor event is identifiable. | The sources estimate radioactive dust beneath a casing or recount an event under water. | The relation alone is depictable. A panel cannot substantiate the entire utterance. Both published originals remain listening material. |
| Board colour control, retired | Say whether the boards have the same colour. | The board colour is constant. | Introduces two boards. | The target relation is irrelevant. |
| Mixed-deck drivers, 16 lexical trials across eight images | Select the driver of the vehicle named in the question. | Associates each driver with a car or bus. | The statement supplies the arrests and intoxication. The question identifies the requested vehicle. | *auta/autobusu* selects the person. Click the driver or their vehicle. The detailed arrest statement is redundant for that selection, so success supports vehicle discrimination only. |
| Mixed-deck shirt control, one trial | Choose yes or no about matching shirt colours. | One shirt is red, one blue. | The question asks about colour; the work-start statement is extraneous. | Target-free control, unsuitable for inferring vehicle comprehension. |
| Arrow direction and other interface checks, removed | Previously, identify the beginning or explain how to compare panels. | The convention itself supplies the answer. | No target-bearing Slovak is needed. | Explanatory material only. |
| Factory and clinical paths | Hear audio-only questions. | No picture. | The factory questions contrast starting and ending operations. Clinical prompts associate named patients with a procedure. | Neither needs visual reference. The factory questions retain their response and original question during feedback. |

In the revised clothing and spatial paths, picture choices are finite practice sets. They produce practice events separately from assessment results. The previous receipts applied to different questions. No new independent learner validation or transfer estimate is available. Speech comparison samples and historical evidence packets remain recordings of what was previously evaluated.

## Files for this revision

- Playable assets: `builder/demo/listening-paths/bundle.js`, `builder/demo/listening-paths/player.js`, `builder/demo/listening-paths/sequences.json`, `builder/demo/mixed-deck/index.html`.
- Authoring and playback: `builder/scaffold/examples.py`, `builder/scaffold/package.py`, `builder/scaffold/player.js`, `builder/media.py`, `builder/scene_answers.py`.
- Fixtures and checks: `builder/scaffold/evidence/reported-action-negative.json`, `builder/scaffold/evidence/driver-red-shirt-side.json`, `builder/scaffold/browser_smoke.py`, `builder/tests/visual_practice.py`, `builder/tests/policy-browser.cjs`.
- Research: `docs/experiments/visual-grounding-audit.md`, `docs/research/exercise-failure-mode-catalogue.md`, `docs/research/exercise-construction-strategy-catalogue.md`.
