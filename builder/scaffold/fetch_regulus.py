"""Retrieve the pinned Slovak CPU distribution into a disposable model directory."""
import json
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from regulus_preview import REVISION

def main(root):
    base='https://huggingface.co'
    repo='mmmhusto/Regulus'
    with urllib.request.urlopen(f'{base}/api/models/{repo}/revision/{REVISION}') as response:
        files=[f['rfilename'] for f in json.load(response)['siblings']]
    required=[f for f in files if f.startswith('tts_slovak/') or f in
              ('web/text.onnx','web/decoder.onnx','web/regulus5.onnx','web/voices.json','README.md')]
    def fetch(name):
        path=root/name
        path.parent.mkdir(parents=True,exist_ok=True)
        temp=path.with_suffix(path.suffix+'.part')
        urllib.request.urlretrieve(f'{base}/{repo}/resolve/{REVISION}/{name}',temp)
        temp.replace(path)
    with ThreadPoolExecutor(max_workers=4) as workers:list(workers.map(fetch,required))
    # Three independent ORT sessions otherwise each allocate a machine-wide pool.
    loader=root/'tts_slovak/__init__.py'
    source=loader.read_text()
    token='opts = ort.SessionOptions()'
    if source.count(token)!=1:raise ValueError('Unexpected upstream loader')
    loader.write_text(source.replace(token,token+'\n        opts.intra_op_num_threads = 2\n        opts.inter_op_num_threads = 1'))
if __name__=='__main__':main(Path(sys.argv[1]))
