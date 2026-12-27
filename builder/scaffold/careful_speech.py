"""Generate deliberately separated Slovak words with a short inter-word rest."""
import argparse
import json
import sys
import wave
from pathlib import Path

import numpy as np
import onnxruntime as ort
from piper_tts.config import PiperConfig, SynthesisConfig
from piper_tts.voice import PiperVoice

parser = argparse.ArgumentParser()
parser.add_argument('-m', type=Path, required=True)
parser.add_argument('-d', type=Path, required=True)
parser.add_argument('--length-scale', type=float, required=True)
args = parser.parse_args()
options = ort.SessionOptions()
options.intra_op_num_threads = options.inter_op_num_threads = 1
voice = PiperVoice(session=ort.InferenceSession(str(args.m), options, providers=['CPUExecutionProvider']),
                   config=PiperConfig.from_dict(json.loads(Path(str(args.m)+'.json').read_text())))
rate = voice.config.sample_rate
config = SynthesisConfig(length_scale=args.length_scale)
gap = bytes(2 * round(rate * .12))
cache = {}

def spoken(word):
    if word not in cache:
        chunks = [chunk.audio_int16_array for chunk in voice.synthesize(word, syn_config=config)]
        samples = np.concatenate(chunks)
        # Retain weak word boundaries, remove only the model's long edge silence.
        active = np.flatnonzero(np.abs(samples.astype(np.int32)) > 45)
        if not len(active):
            raise ValueError(f'No speech for {word!r}')
        margin = round(rate * .012)
        cache[word] = samples[max(0, active[0]-margin):active[-1]+1+margin].tobytes()
    return cache[word]

for index, phrase in enumerate(sys.stdin):
    with wave.open(str(args.d / f'{index}.wav'), 'wb') as stream:
        stream.setparams((1, 2, rate, 0, 'NONE', 'not compressed'))
        stream.writeframes(gap.join(spoken(word) for word in phrase.split()))
