"""Independent text-only person solver. No imports from generator or mutation code."""
import json
import lzma
import re
import sys
from collections import defaultdict
from pathlib import Path

def words(sentence):
    return re.findall(r"[^\W\d_]+", sentence.casefold(), re.UNICODE)

def infer(sentence, index):
    votes = {person for word in words(sentence) for person in index.get(word,())}
    return next(iter(votes)) if len(votes)==1 else "inconclusive"

def collect(packets, morphology):
    wanted={s.encode() for p in packets for s in words(p["statement"])}
    if not wanted:
        return {}
    index=defaultdict(set)
    with lzma.open(morphology,"rb") as stream:
        for line in stream:
            _,spelling,tag=line.rstrip().split(b"\t")
            if spelling not in wanted: continue
            match=re.fullmatch(rb"VK.s([abc])[+-]",tag)
            if match:
                index[spelling.decode()].add({b"a":"Hovoriaci.",b"b":"Oslovený.",b"c":"third person"}[match[1]])
    return {p["id"]:infer(p["statement"],index) for p in packets}

if __name__=="__main__":
    packets=json.loads(Path(sys.argv[1]).read_text())
    answers=collect(packets,sys.argv[2])
    Path(sys.argv[3]).write_text(json.dumps(answers,ensure_ascii=False,indent=2)+"\n")
