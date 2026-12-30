"""Confirm, after rebuilding Earbuilder's image, that every media, browser and agent tool can be found and imported.

Run by hand; it is not part of make -C builder test. It never skips: it exits 1 and lists what is missing."""
from __future__ import annotations
import importlib
import importlib.metadata
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Mapping

REPO=Path(__file__).resolve().parents[2]
EXECUTABLES=('ffmpeg','piper','chromium','/usr/bin/chromedriver','codex')
MODULES=('numpy','scipy.signal','soundfile','onnx','onnxruntime','piper_tts.voice',
         'piper_tts.patch_voice_with_alignment','piper_tts.config','selenium.webdriver','PIL')

@dataclass(frozen=True)
class Observation:
    executables:Mapping[str,bool]
    modules:Mapping[str,bool]
    versions:Mapping[str,str|None]
    mp3:bool

@dataclass(frozen=True)
class Deps:
    which:Callable
    import_module:Callable
    version:Callable
    requirements:Path

def parse_pins(text:str)->dict[str,str]:
    """name -> version for each name==version line of container/python-requirements.txt."""
    lines=(l.strip() for l in text.splitlines())
    return dict(l.split('==',1) for l in lines if l and not l.startswith('#'))

def observe(pins,which,import_module,version)->Observation:
    imported={}
    for name in MODULES:
        try:imported[name]=import_module(name)
        except ImportError:imported[name]=None
    def found(dist):
        try:return version(dist)
        except importlib.metadata.PackageNotFoundError:return None
    soundfile=imported.get('soundfile')
    return Observation(executables={e:which(e) is not None for e in EXECUTABLES},
                       modules={m:imported[m] is not None for m in MODULES},
                       versions={d:found(d) for d in pins},
                       mp3=soundfile is not None and 'MP3' in soundfile.available_formats())

def problems(pins,obs:Observation)->tuple[str,...]:
    return (*(f'executable not found: {e}' for e,ok in obs.executables.items() if not ok),
            *(f'module cannot be imported: {m}' for m,ok in obs.modules.items() if not ok),
            *(f'{d}: expected {pins[d]}, found {"nothing installed" if v is None else v}'
              for d,v in obs.versions.items() if v!=pins[d]),
            *(() if obs.mp3 else ('soundfile cannot write MP3',)))

def main(argv,deps:Deps,out,err)->int:
    pins=parse_pins(deps.requirements.read_text(encoding='utf-8'))
    found=problems(pins,observe(pins,deps.which,deps.import_module,deps.version))
    if not found:
        print('toolchain ok',file=out);return 0
    for line in found:print(line,file=err)
    return 1

if __name__=='__main__':
    sys.exit(main(sys.argv[1:],Deps(shutil.which,importlib.import_module,importlib.metadata.version,
                                    REPO/'container/python-requirements.txt'),sys.stdout,sys.stderr))
