# Private dramatic listening pilot

Open [review/index.html](review/index.html) locally, with sound. Each clip presents a Slovak statement and question, a three-second response interval, then one model answer. Answer before reading the research materials. A picture, where shown, belongs to that specific clip. Numbered MP3 files without pictures can be played individually. Use [diagnostics/index.html](diagnostics/index.html) separately for disputed, rejected and inconclusive items.

For independent review, record the clip number, spoken answer, uncertainty, plausible alternatives, awkward wording, pronunciation, intonation and any clue that allowed guessing. Disclose targets, sources, expected answers and evaluator comments only afterwards. Text-only reviewers can start with blind.json and its two PNGs, recording all answers before opening key.json. Package membership itself discloses screening status. Use the mixed listening/index.html to hide that information.

## Reproduction

Run from this directory on GNU/Linux. The recorded environment used Poppler 25.03.0, Python 3, Pillow, Piper TTS 1.9.2, ONNX Runtime 1.32.0, the local sk_SK-lili-medium voice and FFmpeg 7.1.6. The voice file and adjacent JSON configuration are expected under /tmp. No provider API is required. The frozen model adjudications are inputs to packaging. Re-running synthesis or recruiting another evaluator need not reproduce waveform bytes or subjective verdicts.

```sh
curl -fL 'https://www.theatre.sk/sites/default/files/2025-08/3_ARTUR.KNIHA_.ok_.pdf' -o /tmp/drama-artur.pdf
curl -fL 'https://www.oslovma.hu/Archiv/Citanka8.pdf' -o /tmp/drama-reader.pdf
sha256sum /tmp/drama-{artur,reader}.pdf /tmp/sk_SK-lili-medium.onnx
pdftotext -layout /tmp/drama-artur.pdf /tmp/drama-artur.txt
pdftotext -layout /tmp/drama-reader.pdf /tmp/drama-reader.txt
python3 extract.py
python3 scenes.py
python3 build.py
python3 verify.py
/tmp/vocab-piper-env/bin/python audio.py
python3 package.py
```

Recorded SHA-256 digests, in command order:

```text
1ba8c3a054df28ff0b3ed69b42a82cf179c897b40e4488ffff0c4aede8a73a49
87471787a33133861f88370366d84e410f5ea40d4bcb392243af3ec9baa62c49
5e157712483b66d99289e663ca5728bceb4b4e48d84d837c58796b2f9690de16
```

The source parser depends on those two editions and the PDF layout. Anchor IDs index candidates.json. Family IDs join families.json, key.json and both verdict files. The prompt IDs join blind.json and each elicitation. audio-key.json maps shuffled filenames back to family, condition and picture. checks.json records the literal mutation audit; its order flags are investigator annotations. The construction entries are expert-authored experimental observations. Running build.py regenerates the frozen material; it does not autonomously discover new exercises.

After packaging, run `python3 validate-media.py` to check each player asset and decode every MP3 to detect the response interval at −50 dB. This is a signal-level test. Pronunciation and intonation await listening review.

Save reviewer observations in a copy of [human-review.tsv](human-review.tsv). For an entirely blind text elicitation, seal the filled answers before opening any key. For audio, the supplied answer follows the pause, so record or speak the answer during the pause. On a second pass, listen for long vowels, word stress, question intonation and whether the response interval was sufficient.

**Update 2026-12-28: current paths.** The source data now lives in the checkout's `data/` directory, fetched and checksum-verified with `builder/source_data.py fetch`. Run the snippet in [`builder/README.md` § Replaying older experiments](../../builder/README.md#replaying-older-experiments) first; it recreates the `/tmp` links to `data/` and points `/tmp/vocab-piper-env` at the image's Python and `piper` command. Still run the two PDF downloads to `/tmp/drama-artur.pdf` and `/tmp/drama-reader.pdf` and their `pdftotext` conversions; the snippet and the image provide none of these. Run the remaining commands unchanged, from their documented directories. Other `/tmp` inputs and the output directories in this file keep their historical meaning; the text above records the commands as they were run.
