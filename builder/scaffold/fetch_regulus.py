"""Retrieve the pinned Slovak CPU distribution of Regulus into the data directory (data/regulus/ by default)."""
from __future__ import annotations
import json
import os
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Callable, Literal, Mapping

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import source_data
from source_data import InvalidRoot
from regulus_preview import FINGERPRINTS, REVISION

BASE='https://huggingface.co'
REPO='mmmhusto/Regulus'
MARKER='.fetched.json'
GRAPHS=('web/text.onnx','web/decoder.onnx','web/regulus5.onnx','web/voices.json')

# required() of the file listing of revision REVISION, which is pinned, so the list is fixed and the skip
# needs no network. Retrieved 2026-12-28 from
# https://huggingface.co/api/models/mmmhusto/Regulus/revision/c0f0aadf7f67f6dc06e784477dabe6b566d8b0aa
INVENTORY:tuple[str,...]=(
    'README.md',
    'tts_slovak/__init__.py',
    'tts_slovak/__main__.py',
    'tts_slovak/frontend/__init__.py',
    'tts_slovak/frontend/context.py',
    'tts_slovak/frontend/data/foreign.tsv',
    'tts_slovak/frontend/data/g2p_hard.txt',
    'tts_slovak/frontend/data/nouns.tsv',
    'tts_slovak/frontend/g2p.py',
    'tts_slovak/frontend/lexicon.py',
    'tts_slovak/frontend/normalize.py',
    'tts_slovak/frontend/numbers.py',
    'tts_slovak/frontend/phonemes.py',
    'tts_slovak/frontend/pipeline.py',
    'tts_slovak/frontend/ssml.py',
    'tts_slovak/mas.py',
    'tts_slovak/model.py',
    'web/decoder.onnx',
    'web/regulus5.onnx',
    'web/text.onnx',
    'web/voices.json',
)

PATCH='opts.intra_op_num_threads = 2'

def default_root(environ:Mapping[str,str])->Path|InvalidRoot:
    root=source_data.data_root(environ,source_data.REPO)
    return root if isinstance(root,InvalidRoot) else source_data.regulus_dir(root)

def required(files:list[str])->list[str]:
    return [f for f in files if f.startswith('tts_slovak/') or f in (*GRAPHS,'README.md')]

def _is_digest(value:object)->bool:
    return isinstance(value,str) and len(value)==64 and set(value)<=source_data.HEX

def marker_files(marker:object,inventory:tuple[str,...])->Mapping[str,str]|None:
    """The marker's digests, only when it records exactly the pinned inventory of REVISION."""
    if not isinstance(marker,dict) or marker.get('revision')!=REVISION:return None
    files=marker.get('files')
    if not isinstance(files,dict) or set(files)!=set(inventory):return None
    return files if all(map(_is_digest,files.values())) else None

def _matches(root:Path,expected:Mapping[str,str])->bool:
    """Every named file exists, is readable and has its expected digest."""
    return all(source_data.file_sha256(root/n)==d for n,d in expected.items())

def _digests(root:Path,inventory:tuple[str,...])->dict[str,str]|None:
    """The digest of every inventory file, or None when one is missing or unreadable."""
    digests={n:source_data.file_sha256(root/n) for n in inventory}
    return digests if all(isinstance(d,str) for d in digests.values()) else None

def is_complete(root:Path,fingerprints:Mapping[str,str],inventory:tuple[str,...]=INVENTORY)->bool:
    """True only when the marker of a verified fetch matches every installed file; never raises for a damaged cache."""
    try:marker=json.loads((root/MARKER).read_text(encoding='utf-8'))
    except (OSError,ValueError):return False
    files=marker_files(marker,inventory)
    if files is None:return False
    if not _matches(root/'web',fingerprints):return False
    try:patched=PATCH in (root/'tts_slovak/__init__.py').read_text(encoding='utf-8')
    except (OSError,UnicodeDecodeError):return False
    return patched and _matches(root,files)

def patch_loader(root:Path)->None:
    # Three independent ORT sessions otherwise each allocate a machine-wide pool.
    loader=root/'tts_slovak/__init__.py'
    source=loader.read_text(encoding='utf-8')
    token='opts = ort.SessionOptions()'
    if source.count(token)!=1:raise ValueError('Unexpected upstream loader')
    loader.write_text(source.replace(token,token+'\n        '+PATCH+'\n        opts.inter_op_num_threads = 1'),encoding='utf-8')

def fetch_into(root:Path,list_files:Callable[[],list[str]],download:Callable[[str,Path],None],
               fingerprints:Mapping[str,str]=FINGERPRINTS,inventory:tuple[str,...]=INVENTORY
               )->Literal['present','fetched','mismatch','failed']:
    """Fetch the pinned inventory; a marker is written only after a complete, verified fetch."""
    if is_complete(root,fingerprints,inventory):return 'present'
    try:(root/MARKER).unlink(missing_ok=True)
    except OSError:pass
    if set(required(list_files()))!=set(inventory):return 'mismatch'
    with ThreadPoolExecutor(max_workers=4) as workers:
        list(workers.map(lambda name:download(name,root/name),inventory))
    if _digests(root,inventory) is None:return 'failed'
    try:patch_loader(root)
    except (OSError,UnicodeDecodeError):return 'failed'
    if not _matches(root/'web',fingerprints):return 'mismatch'
    files=_digests(root,inventory)
    if files is None:return 'failed'
    (root/MARKER).write_text(json.dumps({'revision':REVISION,'files':files},indent=1)+'\n',encoding='utf-8')
    return 'fetched'

def cli(argv:list[str],environ:Mapping[str,str],fetch=fetch_into,err=sys.stderr)->int:
    root=Path(argv[0]) if argv else default_root(environ)
    if isinstance(root,InvalidRoot):
        print(f'fetch_regulus.py: {root.reason}',file=err);return 2
    status=fetch(root)
    if status=='mismatch':
        print(f'fetch_regulus.py: the file listing or fingerprints differ from Regulus revision {REVISION}',file=err);return 1
    if status=='failed':
        print(f'fetch_regulus.py: the download into {root} is incomplete: a file is missing or unreadable, or the loader could not be patched',file=err);return 1
    print(f'{status} {root}');return 0

def hf_list()->list[str]:
    with urllib.request.urlopen(f'{BASE}/api/models/{REPO}/revision/{REVISION}') as response:
        return [f['rfilename'] for f in json.load(response)['siblings']]

def hf_download(name:str,path:Path)->None:
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix(path.suffix+'.part')
    urllib.request.urlretrieve(f'{BASE}/{REPO}/resolve/{REVISION}/{name}',temp)
    temp.replace(path)

if __name__=='__main__':
    sys.exit(cli(sys.argv[1:],os.environ,lambda root:fetch_into(root,hf_list,hf_download)))
