"""Let Piper articulate short boundaries inside one slow, continuous utterance."""
import argparse
import json
from pathlib import Path
import re
import sys
import wave

import onnxruntime as ort
from piper_tts.config import PiperConfig,SynthesisConfig
from piper_tts.voice import PiperVoice

parser=argparse.ArgumentParser()
parser.add_argument('-m',type=Path,required=True)
parser.add_argument('-d',type=Path,required=True)
parser.add_argument('--length-scale',type=float,required=True)
args=parser.parse_args()
options=ort.SessionOptions()
options.intra_op_num_threads=options.inter_op_num_threads=1
voice=PiperVoice(session=ort.InferenceSession(str(args.m),options,providers=['CPUExecutionProvider']),
                 config=PiperConfig.from_dict(json.loads(Path(str(args.m)+'.json').read_text())))
for index,text in enumerate(sys.stdin):
    marked=re.sub(r'(?<=\w)\s+(?=\w)',', ',text.strip())
    with wave.open(str(args.d/f'{index}.wav'),'wb') as out:
        voice.synthesize_wav(marked,out,syn_config=SynthesisConfig(length_scale=args.length_scale))
