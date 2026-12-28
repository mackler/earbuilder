# Offline dictionary and neural speech pilot

The downloaded Slovak Kaikki JSONL occupied 57,679,634 bytes. Searching nine matching headword records for the eleven diagnostics found 15 sense examples. None contained its requested exact spelling as a token. Two requested lemmas had no matching headword. The UD dev split therefore added occurrence evidence for six requests. Neither token matching nor an example field establishes a reviewed sense match or a right to adapt a third-party quotation. This small sample only measures examples attached to matching headwords in this particular extraction. See the [counts](../../experiments/feasibility/dictionary-counts.txt) and [publisher's extraction notes](https://kaikki.org/dictionary/Slovak/index.html).

The isolated Piper 1.9.2 runtime with ONNX Runtime 1.32.0 loaded sk_SK-lili-medium locally. The runtime occupied 180 MiB on disk and the single-speaker model approximately 61 MiB. Its card specifies 22,050 Hz and identifies a CC0 dataset and an English base-model lineage. Verify engine, model and output terms independently before distribution. The baseline eSpeak NG 1.52.0 exposes one Slovak base voice and variable speed. Azure lists ViktoriaNeural and LukasNeural as remote alternatives. No remote TTS account, pricing tier or upload was tested. [Piper model card](https://huggingface.co/rhasspy/piper-voices/blob/6f75de497640247e030d7607ac2a5fe335b6f8e9/sk/sk_SK/lili/medium/MODEL_CARD) · [eSpeak NG](https://github.com/espeak-ng/espeak-ng) · [Azure voice catalog](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support)

Synthetic V-L01 was rendered with length scale 1 and three separate Piper process starts, then FFmpeg encoded and decoded the assembled exercise. The decoded file contained 6.959 seconds, including the inserted three-second response interval, and occupied 56,467 bytes. The decode-length, quiet pause and non-silent answer checks passed. Elapsed time including model startup, encoding and decoding was 27.93 s. ONNX Runtime warned that it could not persist a telemetry device ID. No listening scores were collected. For blind listening, shuffle neural and baseline samples, hear each before seeing the transcript, answer during the pause, then record pronunciation, vowel length, stress, question contour, intelligibility, pace and accidental emphasis. Technical playback success alone cannot establish AC-14.

## Replay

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

**Update 2026-12-28: current paths.** The source data now lives in the checkout's `data/` directory, fetched and checksum-verified with `builder/source_data.py fetch`. Run the snippet in [`builder/README.md` § Replaying older experiments](../../builder/README.md#replaying-older-experiments) first; it recreates the `/tmp` links to `data/` and points `/tmp/vocab-piper-env` at the image's Python and `piper` command. Do not run this block's download and environment-creation commands (`curl ... -o /tmp/...`, `uv venv`, `uv pip install`) that target the linked names: the Kaikki `curl` download to `/tmp/vocab-kaikki.jsonl`, the Lili `curl` loop to `/tmp/$f`, `uv venv /tmp/vocab-piper-env` and `uv pip install --python /tmp/vocab-piper-env/bin/python ...`. A download would write unverified bytes through the link into `data/`, and the `uv` commands would rebuild the retired Piper environment by hand. Run the remaining commands unchanged, from their documented directories. Other `/tmp` inputs and the output directories in this file keep their historical meaning; the text above records the commands as they were run.
