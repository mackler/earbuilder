"""Render connected Slow speech once and insert silence at Piper's word boundaries."""
import argparse
import json
import sys
import wave
from pathlib import Path

import numpy as np
import onnx
import onnxruntime as ort
from piper_tts.config import PiperConfig, SynthesisConfig
from piper_tts.patch_voice_with_alignment import add_alignment_output
from piper_tts.voice import PiperVoice

parser = argparse.ArgumentParser()
parser.add_argument('-m', type=Path, required=True)
parser.add_argument('-d', type=Path, required=True)
parser.add_argument('--length-scale', type=float, required=True)
args = parser.parse_args()
model = onnx.load(str(args.m))
add_alignment_output(model)
options = ort.SessionOptions()
options.intra_op_num_threads = options.inter_op_num_threads = 1
voice = PiperVoice(session=ort.InferenceSession(model.SerializeToString(), options, providers=['CPUExecutionProvider']),
                   config=PiperConfig.from_dict(json.loads(Path(str(args.m)+'.json').read_text())))
config = SynthesisConfig(length_scale=args.length_scale)
rate = voice.config.sample_rate
gap = bytes(2 * round(rate * .09))

def render(text):
    words = text.split()
    sentences = voice.phonemize(text)
    phonemes = [p for sentence in sentences for p in sentence]
    if phonemes.count(' ') != len(words)-1:
        # eSpeak may join a preposition to its complement. Keep the word
        # boundary explicit while still synthesizing the entire phrase at once.
        phonemes = []
        for word in words:
            if phonemes:phonemes.append(' ')
            phonemes.extend(p for sentence in voice.phonemize(word) for p in sentence if p!=' ')
    ids = voice.phonemes_to_ids(phonemes)
    audio, durations = voice.phoneme_ids_to_audio(ids, config, include_alignments=True)
    if durations is None or len(durations)!=len(ids):
        raise ValueError('Missing phoneme alignment for '+text)
    normalized = audio / max(.01, np.max(np.abs(audio)))
    pcm = np.clip(normalized*32767,-32768,32767).astype('<i2').tobytes()
    space_id = voice.config.phoneme_id_map[' '][0]
    ends = np.cumsum(durations)
    cuts = [2*int(ends[i]) for i,id_ in enumerate(ids) if id_==space_id]
    if len(cuts)!=len(words)-1 or not all(0<c<len(pcm) for c in cuts):
        raise ValueError('Unresolved word boundary in '+text)
    boundaries = [0,*cuts,len(pcm)]
    separated = gap.join(pcm[a:b] for a,b in zip(boundaries,boundaries[1:]))
    return pcm,separated

for index,line in enumerate(sys.stdin):
    for suffix,pcm in zip(('slow','careful'),render(line.strip()),strict=True):
        with wave.open(str(args.d / f'{index}-{suffix}.wav'),'wb') as stream:
            stream.setparams((1,2,rate,0,'NONE','not compressed'))
            stream.writeframes(pcm)
