"""Render synthetic fixture V-L01, decode and verify the response interval."""
from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile
import time
import wave
from array import array

def render(item, speed, output, piper=(), batch=False, pause=3):
    timeout = float(os.environ.get("VOCAB_TOOL_TIMEOUT", "120"))
    start = time.monotonic()
    with tempfile.TemporaryDirectory() as tmp:
        frames = []
        fields = ("statement", "question", "answer")
        if batch:
            executable, model = piper
            subprocess.run([executable, "-m", model, "--length-scale", speed, "-d", tmp],
                           input="\n".join(item[field] for field in fields)+"\n", text=True, check=True, timeout=timeout)
            waves = sorted(Path(tmp).glob("*.wav"), key=lambda path: int(path.stem))
            if len(waves) != len(fields):
                raise ValueError("Expected one Piper waveform per utterance")
        for index, field in enumerate(fields):
            wav = Path(tmp) / (field + ".wav")
            if batch:
                wav = waves[index]
            elif piper:
                executable, model = piper
                subprocess.run([executable, "-m", model, "--length-scale", speed, "-f", wav],
                               input=item[field], text=True, check=True, timeout=timeout)
            else:
                subprocess.run(["espeak-ng", "-v", "sk", "-s", speed, "-w", wav, item[field]], check=True, timeout=timeout)
            with wave.open(str(wav)) as source:
                assert (source.getframerate(), source.getnchannels(), source.getsampwidth()) == (22050, 1, 2)
                frames.append(source.readframes(source.getnframes()))
        pause_start = sum(map(len, frames[:2])) // 2
        raw = frames[0] + frames[1] + bytes(round(pause * 22050) * 2) + frames[2]
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", "22050", "-ac", "1",
                        "-i", "-", "-codec:a", "libmp3lame", "-b:a", "64k", output], input=raw, check=True, timeout=timeout)
        decoded = subprocess.check_output(["ffmpeg", "-v", "error", "-i", output, "-f", "s16le", "-"], timeout=timeout)
        samples = array("h", decoded)
        # FFmpeg/MP3 gapless metadata can leave final-frame padding. Check
        # temporal alignment against each input on the decoded timeline.
        if abs(len(decoded)-len(raw)) > 2 * 576:
            raise ValueError(f"MP3 length mismatch: {len(raw)//2} input, {len(decoded)//2} decoded")
        cursor = 0
        for index, frame in enumerate(frames):
            if index == 2:
                cursor += round(pause*22050)
            source = array("h", frame)
            size = min(len(source), len(decoded)//2-cursor)
            observed = array("h", decoded[2*cursor:2*(cursor+size)])
            x, y = source[:size:8], observed[::8]
            energy = sum(v*v for v in x) * sum(v*v for v in y)
            if not energy or sum(a*b for a,b in zip(x,y))/energy**0.5 < 0.9:
                raise ValueError(f"Utterance {index+1} missing, reordered or misaligned")
            cursor += len(source)
        middle = samples[pause_start+2205:pause_start+round(pause*22050)-2205]
        assert max(map(abs, middle)) < 8
        assert max(map(abs, samples[pause_start+round(pause*22050):])) > 100
        return len(samples)/22050, Path(output).stat().st_size, time.monotonic()-start


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    item = json.loads((root / "examples/valid/listening.json").read_text())[0]["variants"][0]
    speed, output, *piper = sys.argv[1:]
    print(speed, *render(item, speed, output, piper))
