
# Immediate implementation priority: Slovak speech quality improvement

## 1. Objective

The product owner finds the current synthesized Slovak speech substantially inadequate for language learning.

Some words are not pronounced clearly or correctly, and the listening experience is sufficiently unpleasant to interfere with evaluating other application features.

Treat this as an immediate implementation blocker.

The objective of this task is to obtain sufficiently clear, natural and correctly pronounced Slovak speech to allow practical use of the existing application and continued investigation of its pedagogical features.

Do not attempt to find the theoretically optimal speech synthesis system before making progress.

Find a satisfactory, practical replacement or alternative to the current Piper voice, integrate it into the application and regenerate representative existing learning material.

## 2. Scope

Do not substantially redesign:

- Exercise generation.
- Linguistic source retrieval.
- Exercise-group validation.
- Progressive sentence expansion.
- Adaptive learning.
- Task-language scaffolding.
- The application interface.

Preserve all existing functionality while improving speech synthesis.

Make changes to the audio architecture only where necessary to support improved speech quality, independently generated speaking rates and multiple voices.

## 3. Investigate the existing problem

Inspect the current speech-generation implementation and representative generated recordings.

Determine whether the observed problems may arise from:

- The Piper voice model itself.
- Phonemization.
- Incorrect text normalization.
- Synthesis parameters.
- Incorrect pronunciation of Slovak words.
- Inappropriate speaking rate.
- Audio assembly.
- Audio encoding.
- Resampling.
- Clipping or normalization.
- Incorrect handling of word boundaries.
- Artificially inserted pauses.

Do not assume that changing MP3 bitrate or encoding parameters will correct linguistic pronunciation errors.

Use the original synthesized WAV files where available to distinguish synthesis defects from subsequent audio-processing defects.

Keep the existing Piper Lili voice as a comparison baseline.

## 4. Priority synthesis alternatives

Investigate the following alternatives in practical order.

### A. Regulus

https://huggingface.co/mmmhusto/Regulus

This is a particularly attractive candidate because it provides a dedicated Slovak model intended for local execution.

Attempt to obtain and execute it locally.

Generate actual recordings using representative material from the existing application.

Do not merely summarize its published model description.

### B. Microsoft Azure Neural Text-to-Speech

Investigate:

- `sk-SK-LukasNeural`
- `sk-SK-ViktoriaNeural`

Use documented, authorized interfaces.

Investigate available free-tier usage and account requirements.

### C. Google Cloud Text-to-Speech

Investigate Slovak Chirp 3 HD voices, including male and female alternatives.

Use documented, authorized interfaces and investigate available free-tier usage.

### D. ElevenLabs

Investigate voices suitable for native Slovak pronunciation and the available Slovak-capable speech synthesis models.

### E. Additional locally executable models

Investigate F5-TTS Slovak or other promising locally executable models if they can be assessed without excessive effort.

Give priority to working solutions over extensive surveys.

Prefer local execution, free software and open models where they provide satisfactory quality.

However, the product owner considers speech quality sufficiently important that inexpensive cloud-based synthesis is acceptable for investigation.

Do not purchase subscriptions, incur charges or create accounts requiring the owner's personal information without approval.

Where credentials are required, explain precisely what the owner must provide.

Do not stop the local investigation merely because cloud credentials are unavailable.

## 5. Practical listening comparison

Create a small comparison collection using actual linguistic material already present in the application.

Include approximately 10–15 representative utterances, covering:

- Isolated target word-forms.
- Contrasting words.
- Short phrases.
- Reflexive verb constructions.
- Ordinary spoken questions.
- Naturally inflected Slovak expressions.
- Progressive sentence expansions.
- Longer published sentences.
- Existing task instructions.

Include examples for which the product owner has encountered pronunciation or intelligibility problems, where identifiable.

Synthesize identical text using the available candidate voices.

Provide a simple local HTML comparison player.

Allow the owner to listen to corresponding recordings without navigating the entire vocabulary-learning workflow.

Conceal provider identity initially if practical, but make it easy to reveal afterwards.

Do not substitute synthetic quality metrics for actual listening judgments.

The owner's assessment of whether the speech is usable is an essential acceptance criterion.

Seek independent native Slovak linguistic judgments if readily available, but do not delay delivery of the comparison collection while waiting for them.

## 6. Speaking-rate requirements

The product owner explicitly requires independently generated recordings for different speaking rates.

Do not generate one recording and digitally slow it down to create other speaking rates.

Investigate whether each candidate provider supports genuine synthesis at different requested speaking rates.

Where possible, independently synthesize:

- Natural conversational speech.
- Moderately slow speech.
- Deliberately slow speech.
- Very slow and carefully articulated speech.

Verify the practical behaviour of the provider rather than assuming that its rate parameter necessarily produces natural slower speech.

Do not classify post-processing time stretching as independent synthesis.

If a provider cannot satisfactorily generate one of the requested delivery modes, report that limitation explicitly.

Do not silently route the request to a lower-quality voice.

## 7. Word-separated speech

Preserve the product owner's requested mode below the slowest continuous speaking rate.

In this mode, the individual words should be articulated distinctly, as a human speaker might do when someone is having difficulty following spoken language.

Investigate:

- Independently synthesized individual words.
- Provider-supported deliberate word-separated synthesis.
- Configurable pauses between words.

Compare these techniques by listening.

Do not assume that inserting silence between words in a connected utterance necessarily creates satisfactory word-separated speech.

Also investigate phrase-separated speech as a potentially useful intermediate mode, where this can be done simply.

Distinguish these assistance modes from normal connected speech.

Do not claim that individually pronounced words necessarily reproduce contextual pronunciation in continuous Slovak.

Preserve natural continuous speech as the eventual learning objective.

## 8. Multiple voices

The product owner explicitly wants multiple interchangeable voices.

Support at least three distinct voices where satisfactory alternatives are available.

Prefer a mixture of male and female voices with clear and accurate Slovak pronunciation.

Do not require all voices to originate from the same synthesis provider.

Avoid adding inferior voices simply to reach an arbitrary numerical target.

It is preferable to deliver one excellent working voice immediately than to delay progress until three excellent voices are available.

For subsequently approved voices, allow playback policies such as:

- Consistent selected voice.
- Rotation between voices.
- Balanced randomized selection.
- Different voice on successive repetitions.

Voice assignment must be independent of:

- Target-bearing status.
- Distractor status.
- Correct answer.
- Lexical contrast.
- Exercise-group membership.

Speaker identity must not inadvertently become a guessing clue.

## 9. Audio architecture

Keep linguistic content independent of its audio realizations.

Represent alternative recordings of the same utterance using metadata including:

- Utterance identifier.
- Synthesis provider.
- Model identifier and revision.
- Voice identifier.
- Requested speaking rate.
- Actual synthesis configuration.
- Delivery mode.
- Audio format.
- Duration.
- Quality-review status.

Preserve the existing provider-independent audio architecture where possible.

Implement a replaceable provider interface if the current implementation is too closely coupled to Piper.

Cache recordings by their relevant synthesis parameters.

Do not invoke a synthesis provider every time the learner replays an utterance.

Support regeneration using an alternative provider or voice without reconstructing the linguistic exercise.

Preserve existing recordings until satisfactory replacements have been generated.

## 10. Immediate integration

Once a promising alternative has been demonstrated, integrate it into the existing application.

Regenerate the current demonstration learning paths using the improved voice.

Preserve:

- Preparatory listening sequences.
- Incremental expression expansion.
- Separate statement and question audio.
- Word-separated assistance.
- Targeted distractors.
- Task-language preparation.
- Adaptive progression.
- Published-source provenance.

Allow the owner to switch between available providers or voices without rebuilding unrelated parts of the application.

If only one satisfactory speaking rate is initially available from the improved provider, make that rate usable immediately and document the remaining limitations.

Do not postpone practical integration until every requested rate and voice combination is supported.

## 11. Audio quality criteria

Evaluate the following separately:

- Correct pronunciation.
- Correct Slovak vowel length.
- Correct articulation of consonants.
- Clarity of inflected endings.
- Natural connected speech.
- Correct stress.
- Question intonation.
- Intelligibility of short expressions.
- Intelligibility of complex sentences.
- Naturalness at reduced speaking rates.
- Quality of word-separated speech.
- Consistency.
- Listening fatigue.
- Overall suitability for language acquisition.

Correct pronunciation and intelligibility are more important than emotional expressiveness or theatrical realism.

Do not claim independent linguistic validation where only automated measurements or model judgments are available.

## 12. Cost and practicality

Record for each viable provider:

- Local or remote execution.
- Installation requirements.
- Hardware requirements.
- Voice availability.
- Supported delivery modes.
- Generation speed.
- Monetary cost.
- Free usage allowance.
- Network dependence.
- Data handling.
- Practical integration effort.

Keep these investigations proportionate to the immediate objective.

Do not generate large quantities of potentially unsuitable audio before the owner has heard representative samples.

Use authorized text and approved service access when testing external synthesis services.

## 13. Acceptance criteria

This task succeeds when:

1. The owner has an easily accessible comparison collection of representative Slovak recordings.
2. At least one promising replacement for the current Piper voice has been integrated if technically and operationally feasible.
3. Existing learning sequences can be rendered using that replacement.
4. Speech quality is judged sufficiently satisfactory by the owner to continue evaluating other application features.
5. Independent speaking-rate synthesis and word-separated speech are supported where feasible, with limitations explicitly documented.
6. The audio architecture supports multiple interchangeable voices.
7. Recordings are cached and reusable.
8. Existing pedagogical functionality remains intact.

Do not require a comprehensive speech synthesis benchmark or an optimal provider selection before declaring the immediate implementation useful.

## 14. Deliverables

Produce:

- Working comparison player.
- Representative comparative audio recordings.
- At least one improved synthesis integration where feasible.
- Regenerated existing learning material.
- Instructions for selecting voices and providers.
- Any precise credential or account requirements.
- A brief findings report.
- Updated audio architecture documentation.
- Relevant automated tests.

Keep the report concise.

The principal deliverable is not another extensive investigation. It is improved, playable Slovak audio that enables the product owner to continue using and evaluating the application.
