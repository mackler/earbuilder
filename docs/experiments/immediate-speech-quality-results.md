# Slovak speech audition

[Open the 12-expression comparison](../../builder/demo/speech-comparison/index.html). Start with *obliecť*, *vyzliecť*, *čo si máš obliecť* and *Robí to človek na obrázku?*. Listen for the final consonants, vowel length, the inflected ending and question intonation. The longer sentences test connected speech, numbers and listening fatigue. Each voice has separate usefulness, pronunciation and naturalness ratings from 1 to 5, a volume scale from much too quiet to much too loud, and a listening note for the expression. Ratings are stored separately by delivery. Reveal voice names after listening. Export the notes to share the specific sounds that need work.

## Local result

The comparison pairs Piper Lili with the male Slovak voice `sk_a` from Regulus v5.2, revision `c0f0aadf7f67f6dc06e784477dabe6b566d8b0aa`. Regulus ran on CPU with NumPy, ONNX Runtime, the project's Slovak text frontend and the Regulus 5 vocoder. The three ONNX graphs occupy about 115 MiB. Only the model download used the network. There were no service charges. The model author is mmmhusto; the distribution declares CC BY-SA 4.0. Generated audition material uses the existing teaching phrases and published sentences; their source locators remain in the deck. [Model, attribution and license](https://huggingface.co/mmmhusto/Regulus/tree/c0f0aadf7f67f6dc06e784477dabe6b566d8b0aa) · [Source sentences](../../builder/demo/listening-paths/sequences.json)

**Comparison conditions.** Four sample expressions have independent synthesis at length scales 1.04, 1.22, 1.45 and 1.70. Each setting changes the model's predicted phoneme durations before waveform generation. The first words condition synthesized words separately and inserted silence. The owner heard crackles, found the pauses unnatural, preferred the male pronunciation and found its level too low. Both voices had useful qualities and shortcomings. In the revision, Slow with pauses uses short phrase boundaries in the text frontend at the same synthesis rate as Slow. The engine generates the approach to and release from each boundary in context. The earlier phrase experiment split a long sample at its comma and added a 160 ms gap. Both manually joined conditions were retired following the listening feedback. The revised Lili condition uses native phrase boundaries too. Single words reuse Slow. Neither provider's slowest delivery has an independent native-speaker quality rating.

**What we could isolate.** A retained 22.05 kHz Piper slow WAV for *čo si máš obliecť* peaked near full scale. Its corresponding text in the shipped slow MP3 decoded at the same sample rate; about 0.002% of decoded samples reached or exceeded full scale. The normal MP3 for *obliecť* also decoded at 22.05 kHz. These are checks on the signal chain, not paired listening judgments. The original WAV came from a separate synthesis run. The word-break assembly modifies only that assistance mode and cannot explain difficulties in continuous speech. Regulus instead produces 24 kHz mono audio and uses its own phonemizer. For example, its frontend represents the long vowel in *máš* explicitly and changes the final consonant before the following vowel in *čo si máš obliecť*. Whether that output and its prosody sound usable must be judged by listening.

**Integration.** Open the [listening player](../../builder/demo/listening-paths/index.html), choose **Getting dressed**, select **Regulus · Slovak male (preview)**, then press **Hear expression**. The pilot includes every spoken preparation, prompt, answer and control for that path at Normal, Slow and Slow with pauses. Other paths retain Lili. The voice selector applies consistently to target and control trials; the reviewer can switch voices between repetitions. All twelve comparison expressions offer both voices at the three primary deliveries. Broader regeneration, automated voice rotation and adoption as default await owner approval. Lili remains available throughout the original listening paths.

**Caching and regeneration.** The [audition manifest](../../builder/demo/speech-comparison/recordings.json) records the utterance ID, model revision, voice, seed, vocoder, length scale, delivery mode, sample rate, format, elapsed generation/encoding time, pre-encode duration and review status. The revision aligns the male clip’s K-weighted active-speech RMS with the matching female reference. It measures 20 ms frames, excludes near-silence and applies a smooth peak ceiling before MP3 encoding. The manifest records the decoded level difference and peak. The first Regulus normal recording of *čo si máš obliecť* had an unweighted active-speech level 11.76 dB below Lili. Across the 36 A/B pairings (12 texts × three deliveries), the maximum absolute difference after decoding was 0.13 dB in the K-weighted active-speech measure. The highest male decoded sample peak across these pairings was 0.907 of full scale. The metric checks level consistency; the comparative volume rating remains the listening test. Text and configuration determine the cache key. The player reads local files. The installer builds complete MP3s through the existing segment assembler. For a fresh checkout with the existing CPU Piper Python environment, run these commands from the repository root. The model fetch downloads the pinned inference code and graphs and limits ONNX threads locally. Raw Regulus renders are cached in `builder/.build/regulus-raw/` and the new slow takes in `builder/.build/regulus-delivery/`. The mastering step uses system Python with NumPy and SciPy. SoundFile 0.13.1 provides the tested MP3 encoder; FFmpeg is the fallback. No credentials are required. To regenerate the Lili recordings too, run `python3 builder/scaffold/synthesize.py builder/demo/listening-paths /tmp/vocab-piper-env/bin/python /tmp/sk_SK-lili-medium.onnx` before mastering and installing Regulus.

```sh
python3 builder/scaffold/fetch_regulus.py builder/.build/regulus
OPENBLAS_NUM_THREADS=1 /tmp/vocab-piper-env/bin/python builder/scaffold/regulus_preview.py builder/.build/regulus
OPENBLAS_NUM_THREADS=1 /tmp/vocab-piper-env/bin/python builder/scaffold/regulus_delivery.py builder/.build/regulus slow
OPENBLAS_NUM_THREADS=1 /tmp/vocab-piper-env/bin/python builder/scaffold/regulus_delivery.py builder/.build/regulus words
python3 builder/scaffold/master_preview.py
make -C builder build
VOCAB_CORE="$PWD/builder/.build/vocab-core" PYTHONPATH=builder python3 builder/scaffold/install_voice.py
```

**Update 2026-12-28: current commands.** The image now carries Piper, ONNX Runtime, NumPy and SciPy in its system Python, and the models live in the checkout's gitignored `data/` directory (see [Source data, models and voices](../../builder/README.md#source-data-models-and-voices)). Run from the repository root:

```sh
python3 builder/source_data.py fetch lili-model lili-config
python3 builder/scaffold/fetch_regulus.py
OPENBLAS_NUM_THREADS=1 python3 builder/scaffold/regulus_preview.py "$(python3 builder/source_data.py path regulus)"
OPENBLAS_NUM_THREADS=1 python3 builder/scaffold/regulus_delivery.py "$(python3 builder/source_data.py path regulus)" slow
OPENBLAS_NUM_THREADS=1 python3 builder/scaffold/regulus_delivery.py "$(python3 builder/source_data.py path regulus)" words
python3 builder/scaffold/master_preview.py
make -C builder build
VOCAB_CORE="$PWD/builder/.build/vocab-core" PYTHONPATH=builder python3 builder/scaffold/install_voice.py
```

To regenerate the Lili recordings too, run `python3 builder/scaffold/synthesize.py builder/demo/listening-paths python3 "$(python3 builder/source_data.py path lili-model)"` before mastering and installing Regulus. The text above records the commands as they were run.

After listening approval, passing `--all` to the renderers extends coverage to the remaining paths. Re-run the installer to expose newly complete paths.

## Remote and additional local options

| Candidate | What would be needed for a comparison |
|---|---|
| Azure Neural Speech | An owner-provisioned Azure Speech resource, region and key via private runtime configuration. Select the F0 tier for its published monthly allowance of 500,000 neural characters. Request Slovak Lukas and Viktoria by locale through the regional voices list before synthesis. [Voices](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support?tabs=tts) · [Pricing](https://azure.microsoft.com/en-us/pricing/details/speech/) |
| Google Chirp 3 HD | A billing-enabled project with Cloud Text-to-Speech enabled, a quota project and Application Default Credentials authorized to synthesize. Slovak includes male and female voices. The published HD tier includes the first million characters monthly, then USD 30 per million. [Voice list](https://cloud.google.com/text-to-speech/docs/list-voices-and-types) · [Pricing](https://cloud.google.com/text-to-speech/pricing) |
| ElevenLabs | A privately configured API key with text-to-speech permission, an approved voice ID and a Slovak-capable model such as Multilingual v2. The free plan advertises 10,000 credits monthly; commercial-use rights depend on plan. Voice and model selection affect credit usage. [Models](https://elevenlabs.io/docs/overview/models/) · [Pricing](https://elevenlabs.io/pricing) |
| F5-TTS Slovak | The model card requires numbers to be spelled out. The current demo includes the numeral 1880 and a quantity. Deferred while the working offline alternative receives a listening review. [Model card](https://huggingface.co/petercheben/F5_TTS_Slovak) |

The [owner’s listening results](owner-listening-notes-results.md) document graded differences across expressions and two specific recordings selected for retakes. No cloud synthesis requests were sent. Remote tests would transmit selected text to the provider and require approved service access. A third voice, listener-rated pronunciation, sustained listening fatigue and owner acceptance remain unverified.
