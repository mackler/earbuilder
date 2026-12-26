"""Pinned research adapters, emit TSV occurrences and a separate form inventory."""
import hashlib
import json
import lzma
from pathlib import Path
import sys

lemma, form, corpus, morphology, output = sys.argv[1:]
def verify(path, digest):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != digest:
        raise ValueError(f"unexpected dataset hash: {path}")

verify(corpus, "f3b4d37ac0c4baf08758aaa590f914c9dfbe3afbaa55b1a46c20caf52e11c2d4")
verify(morphology, "1367796465abb0262019fb2c112d33ed45584efd3e8fc989a93dbd4efb388753")
from storage import save
cache = Path(output, "acquisition.json")
cache_id = [lemma, form, hashlib.sha256(Path(__file__).read_bytes()).hexdigest()]
if cache.exists():
    prior = json.loads(cache.read_text())
    if prior["key"] != cache_id:
        raise ValueError("Different retrieval request in existing output directory")
    Path(output,"lemma-forms.txt").write_text(prior["forms"])
    save(Path(output,"inventory.json"), prior["inventory"])
    for row in prior["hits"]:
        print("\t".join(row))
    sys.exit(0)
tags = []
forms = set()
prefix = (lemma+"\t").encode()
with lzma.open(morphology, "rb") as rows:
    for line in rows:
        if not line.startswith(prefix):
            continue
        lexical, spelling, tag = line.decode().rstrip("\n").split("\t")
        if lexical == lemma:
            forms.add(spelling.casefold())
        if lexical == lemma and spelling == form:
            tags.append(tag)
hits = []
for block in Path(corpus).read_text().strip().split("\n\n"):
    lines = block.splitlines()
    citation = next(s[12:] for s in lines if s.startswith("# sent_id = "))
    sentence = next(s[9:] for s in lines if s.startswith("# text = "))
    tokens = [s.split("\t") for s in lines if not s.startswith("#")]
    if not any(r[2] == lemma and r[1].casefold() == form for r in tokens):
        continue
    end = 0
    for index, spelling, lexical, pos, tag, features, *_ in tokens:
        if not index.isdecimal():
            raise ValueError(f"complex tokenization requires review: {citation}")
        start = sentence.index(spelling, end)
        if sentence[end:start].strip():
            raise ValueError(f"token gap: {citation}")
        end = start + len(spelling)
        if lexical == lemma and spelling.casefold() == form:
            hits.append([citation, index, str(start), spelling, tag, features, sentence])
Path(output, "lemma-forms.txt").write_text("\n".join(sorted(forms))+"\n")
record = dict(lemma=lemma, form=form, morphological_tags=sorted(set(tags)), published_hits=len(hits),
              pronunciation=None, morphology="SNK 2015-02-05, research only",
              corpus="UD Slovak-SNK r2.15 dev, CC BY-SA 4.0; attribute source and identify derivatives")
Path(output, "inventory.json").write_text(json.dumps(record, ensure_ascii=False, indent=2))
save(cache,dict(key=cache_id,hits=hits,inventory=record,forms=Path(output,"lemma-forms.txt").read_text()))
for row in hits:
    print("\t".join(row))
