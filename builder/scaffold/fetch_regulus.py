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

PATCH='opts.intra_op_num_threads = 2'

def default_root(environ:Mapping[str,str])->Path|InvalidRoot:
    root=source_data.data_root(environ,source_data.REPO)
    return root if isinstance(root,InvalidRoot) else source_data.regulus_dir(root)

def required(files:list[str])->list[str]:
    return [f for f in files if f.startswith('tts_slovak/') or f in (*GRAPHS,'README.md')]

def is_complete(root:Path,fingerprints:Mapping[str,str])->bool:
    """True only when the marker of a verified fetch matches every installed file."""
    try:marker=json.loads((root/MARKER).read_text(encoding='utf-8'))
    except (OSError,ValueError):return False
    files=marker.get('files') if isinstance(marker,dict) else None
    if marker.get('revision')!=REVISION or not isinstance(files,dict):return False
    if sorted(files)!=sorted(required(list(files))) or not {*GRAPHS,'README.md','tts_slovak/__init__.py'}<=set(files):return False
    if any(source_data.file_sha256(root/'web'/n)!=d for n,d in fingerprints.items()):return False
    loader=root/'tts_slovak/__init__.py'
    if not loader.is_file() or PATCH not in loader.read_text(encoding='utf-8'):return False
    return all(source_data.file_sha256(root/n)==d for n,d in files.items())

def patch_loader(root:Path)->None:
    # Three independent ORT sessions otherwise each allocate a machine-wide pool.
    loader=root/'tts_slovak/__init__.py'
    source=loader.read_text()
    token='opts = ort.SessionOptions()'
    if source.count(token)!=1:raise ValueError('Unexpected upstream loader')
    loader.write_text(source.replace(token,token+'\n        '+PATCH+'\n        opts.inter_op_num_threads = 1'))

def fetch_into(root:Path,list_files:Callable[[],list[str]],download:Callable[[str,Path],None],
               fingerprints:Mapping[str,str]=FINGERPRINTS)->Literal['present','fetched','mismatch']:
    if is_complete(root,fingerprints):return 'present'
    (root/MARKER).unlink(missing_ok=True)
    names=required(list_files())
    with ThreadPoolExecutor(max_workers=4) as workers:
        list(workers.map(lambda name:download(name,root/name),names))
    patch_loader(root)
    if any(source_data.file_sha256(root/'web'/n)!=d for n,d in fingerprints.items()):return 'mismatch'
    files={n:source_data.file_sha256(root/n) for n in names}
    (root/MARKER).write_text(json.dumps({'revision':REVISION,'files':files},indent=1)+'\n',encoding='utf-8')
    return 'fetched'

def cli(argv:list[str],environ:Mapping[str,str],fetch=fetch_into,err=sys.stderr)->int:
    root=Path(argv[0]) if argv else default_root(environ)
    if isinstance(root,InvalidRoot):
        print(f'fetch_regulus.py: {root.reason}',file=err);return 2
    status=fetch(root)
    if status=='mismatch':
        print(f'fetch_regulus.py: downloaded files differ from Regulus revision {REVISION}',file=err);return 1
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
