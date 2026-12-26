# Contrastive semantic selection study

Run in this directory with Python 3.13, the dictionary, morphology and UD files listed in ../lexical/inputs.sha256 and the earlier study outputs present. Use sha256sum -c ../lexical/inputs.sha256 to check input snapshots. Run python3 prepare.py to reproduce packet.json. The frozen protocol, rights and research notes accompany the data. Read generation.md for the arm prompts. The five arm JSON arrays are saved interactive Codex outputs. No reproducible provider API or fixed model snapshot is claimed.

Run python3 screen.py, python3 review.py and python3 metrics.py using the saved model responses. The screen checks unique source span, literal edit, target spelling inventory, sentence punctuation, key difference and scene presence; semantic fidelity and grammaticality need further evidence. For evaluation use evaluation.md with a new context for each blind packet. Preserve elicitation before revealing keys. Stochastic updates should be kept as new runs. Final evaluations do not feed back to generation. Reviewers without knowledge of the experiment can start at review/README.md.

Render with /tmp/vocab-piper-env/bin/python audio.py. RESPONSE_SECONDS sets the response pause (default 3). Each utterance is synthesized locally and encoded as a single-channel MP3 per item with FFmpeg. Open listening/index.html locally or play individual MP3s. All presentations use speech and optional pictures, without written Slovak prompts. Decode-length and evidence checks: python3 verify.py.

Additional replay: python3 tables.py, python3 lexical-audit.py and python3 provenance.py. The last requires audio-key.json. swaps.json and swap-review.md are a separately labelled post-hoc factual association diagnostic. The second visual model evaluation is stored in replicate-elicited.json and replicate-judged.json. For portable listening, unpack listening-review.zip and open index.html.

Run python3 quiet.py for decoded pause verification and python3 pack-media.py to recreate the portable ZIP. The first audio-render command was interrupted. The published pack is the complete second render. All output paths in the review player are relative.
