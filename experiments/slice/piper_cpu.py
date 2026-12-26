#!/usr/bin/env python3
"""Piper batch adapter for this single-speaker pilot, using one CPU inference thread."""
import argparse
import json
import sys
import wave
from importlib.metadata import version
from pathlib import Path
import onnxruntime as ort
from piper_tts.voice import PiperVoice
from piper_tts.config import PiperConfig, SynthesisConfig

parser = argparse.ArgumentParser()
parser.add_argument("--version", action="version",version=f"Piper {version('piper-tts')}, ORT {ort.__version__}, CPU threads=1")
parser.add_argument("-m",type=Path,required=True)
parser.add_argument("-d",type=Path,required=True)
parser.add_argument("--length-scale",type=float,default=1)
args = parser.parse_args()
opts = ort.SessionOptions()
opts.intra_op_num_threads = 1
opts.inter_op_num_threads = 1
voice = PiperVoice(session=ort.InferenceSession(str(args.m),opts,providers=["CPUExecutionProvider"]),
                   config=PiperConfig.from_dict(json.loads(Path(str(args.m)+".json").read_text())))
for i,line in enumerate(sys.stdin):
    with wave.open(str(args.d/f"{i}.wav"),"wb") as stream:
        voice.synthesize_wav(line.strip(),stream,syn_config=SynthesisConfig(length_scale=args.length_scale))
