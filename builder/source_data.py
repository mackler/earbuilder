"""Downloaded source data, models and voices in the checkout's gitignored data directory."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import stat
import sys
import urllib.error
import urllib.request
from dataclasses import asdict,dataclass
from pathlib import Path
from typing import Literal, Mapping

REPO=Path(__file__).resolve().parents[1]
MANIFEST=REPO/'builder/source-data.json'

@dataclass(frozen=True)
class InvalidRoot:
    reason:str

@dataclass(frozen=True)
class ManifestError:
    reason:str

@dataclass(frozen=True)
class Source:
    id:str
    path:str
    url:str
    version:str
    sha256:str
    licence:str
    provenance:str

FIELDS=('id','path','url','version','sha256','licence','provenance')
HEX=frozenset('0123456789abcdef')

def data_root(environ:Mapping[str,str],repo:Path)->Path|InvalidRoot:
    """The data directory: EARBUILDER_DATA when set (it must be absolute), else data/ in the checkout."""
    value=environ.get('EARBUILDER_DATA','')
    if not value:return repo/'data'
    if not Path(value).is_absolute():
        return InvalidRoot(f'EARBUILDER_DATA must be an absolute path, not {value!r}')
    return Path(value)

def _entry_problem(entry:object)->str|None:
    if not isinstance(entry,dict):return 'a source is not an object'
    for field in FIELDS:
        if not isinstance(entry.get(field),str):return f'source field {field!r} is missing or not a string'
    sha=entry['sha256']
    if len(sha)!=64 or not set(sha)<=HEX:return f'source {entry["id"]!r} has no lowercase 64-digit sha256'
    path=Path(entry['path'])
    if not entry['path'] or path.is_absolute() or '..' in path.parts:
        return f'source {entry["id"]!r} has an empty, absolute or escaping path'
    return None

def parse_manifest(value:object)->tuple[Source,...]|ManifestError:
    """Validate a decoded manifest; errors are values, not exceptions."""
    if not isinstance(value,dict) or value.get('version')!='1' or not isinstance(value.get('sources'),list):
        return ManifestError('the manifest must be {"version": "1", "sources": [...]}')
    problem=next((p for p in map(_entry_problem,value['sources']) if p),None)
    if problem:return ManifestError(problem)
    sources=tuple(Source(**{f:e[f] for f in FIELDS}) for e in value['sources'])
    if len({s.id for s in sources})!=len(sources):return ManifestError('duplicate source id')
    if len({Path(s.path) for s in sources})!=len(sources):return ManifestError('duplicate source path')
    return sources

def decide(source:Source,digest:str|None)->Literal['present','download']:
    """A file is present only when its digest matches the manifest."""
    return 'present' if digest==source.sha256 else 'download'

def regulus_dir(root:Path)->Path:
    return root/'regulus'

@dataclass(frozen=True)
class Outcome:
    id:str
    status:str
    path:str
    sha256:str
    detail:str

CHUNK=1<<20

@dataclass(frozen=True)
class Unreadable:
    reason:str

def file_sha256(path:Path)->str|None|Unreadable:
    """The digest of an existing file, None when there is none, Unreadable when it cannot be read; never raises."""
    try:
        mode=path.stat().st_mode
    except (FileNotFoundError,NotADirectoryError):
        return None
    except OSError as error:
        return Unreadable(str(error))
    if not stat.S_ISREG(mode):return None
    digest=hashlib.sha256()
    try:
        with path.open('rb') as handle:
            for chunk in iter(lambda:handle.read(CHUNK),b''):digest.update(chunk)
    except OSError as error:
        return Unreadable(str(error))
    return digest.hexdigest()

def _discard(part:Path)->str:
    """Remove a partial download; a failure is reported, never raised."""
    try:part.unlink(missing_ok=True)
    except OSError as error:return f'; cleanup of {part} failed: {error}'
    return ''

def fetch(source:Source,root:Path,opener=urllib.request.urlopen)->Outcome:
    """Download into <path>.part, then replace the target only when the digest matches the manifest.

    Every filesystem or network failure is the outcome 'failed'; an existing target is left untouched."""
    target=root/source.path
    part=target.with_name(target.name+'.part')
    try:
        target.parent.mkdir(parents=True,exist_ok=True)
        digest=hashlib.sha256()
        with opener(source.url) as response,part.open('wb') as handle:
            for chunk in iter(lambda:response.read(CHUNK),b''):
                digest.update(chunk);handle.write(chunk)
        actual=digest.hexdigest()
        if actual!=source.sha256:
            return Outcome(source.id,'mismatch',str(target),actual,
                           f'expected {source.sha256}, received {actual}; the manifest is not updated automatically'
                           +_discard(part))
        part.replace(target)
    except (OSError,urllib.error.URLError) as error:
        return Outcome(source.id,'failed',str(target),'',str(error)+_discard(part))
    return Outcome(source.id,'fetched',str(target),actual,'')

def _emit(record:dict)->None:
    print(json.dumps(record,ensure_ascii=False),flush=True)

def _select(sources:tuple[Source,...],ids:list[str])->tuple[Source,...]|str:
    known={s.id for s in sources}
    unknown=[i for i in ids if i not in known]
    if unknown:return f'unknown source id: {", ".join(unknown)}'
    return tuple(s for s in sources if not ids or s.id in ids)

def _state(source:Source,digest:str|None|Unreadable)->tuple[Literal['missing','present','mismatch','unreadable'],str]:
    """The status of a cached file, with the reason when it cannot be read."""
    if isinstance(digest,Unreadable):return 'unreadable',digest.reason
    if digest is None:return 'missing',''
    return ('present' if decide(source,digest)=='present' else 'mismatch'),''

def main(argv:list[str],environ:Mapping[str,str])->int:
    parser=argparse.ArgumentParser(prog='source_data.py',description=__doc__)
    parser.add_argument('--manifest',type=Path,default=MANIFEST)
    commands=parser.add_subparsers(dest='command',required=True)
    commands.add_parser('fetch',help='download missing or changed sources').add_argument('ids',nargs='*')
    commands.add_parser('path',help='print the absolute path of a source, or of regulus').add_argument('id')
    commands.add_parser('list',help='show each source and whether it is present')
    args=parser.parse_args(argv)
    def fail(message:str)->int:
        print(f'source_data.py: {message}',file=sys.stderr);return 2
    try:
        sources=parse_manifest(json.loads(args.manifest.read_text(encoding='utf-8')))
    except (OSError,ValueError) as error:
        return fail(f'cannot read manifest {args.manifest}: {error}')
    if isinstance(sources,ManifestError):return fail(f'invalid manifest {args.manifest}: {sources.reason}')
    root=data_root(environ,REPO)
    if isinstance(root,InvalidRoot):return fail(root.reason)
    if args.command=='path':
        if args.id=='regulus':
            print(regulus_dir(root));return 0
        chosen=_select(sources,[args.id])
        if isinstance(chosen,str):return fail(chosen)
        print(root/chosen[0].path);return 0
    if args.command=='list':
        for s in sources:
            state=_state(s,file_sha256(root/s.path))
            _emit({'id':s.id,'path':str(root/s.path),'status':state[0],'version':s.version,'licence':s.licence,
                   **({'detail':state[1]} if state[1] else {})})
        return 0
    chosen=_select(sources,args.ids)
    if isinstance(chosen,str):return fail(chosen)
    def one(s:Source)->Outcome:
        target=root/s.path
        status,reason=_state(s,file_sha256(target))
        if status=='present':return Outcome(s.id,'present',str(target),s.sha256,'')
        if status=='unreadable':return Outcome(s.id,'failed',str(target),'',f'cannot read existing file: {reason}')
        return fetch(s,root)
    statuses=[]
    for s in chosen:
        outcome=one(s)
        _emit(asdict(outcome));statuses.append(outcome.status)
    return 1 if {'mismatch','failed'}&set(statuses) else 0

if __name__=='__main__':
    sys.exit(main(sys.argv[1:],os.environ))
