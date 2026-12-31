"""Offline SNK word lookup and optional localhost player with full-database lookup."""
import argparse
import json
import lzma
from functools import partial
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parent
CATALOG = ROOT/'scaffold/word-inventory.json'
EDITION = 'Slovak Morphological Database, Slovak National Corpus, JÚĽŠ SAV, 2015-02-05 (research extract)'
SEEDS = {'obliecť','vyzliecť','otvoriť','zatvoriť','ruka','pod','nad','noha','auto','písať'}

def rows(path):
    with lzma.open(path, 'rt', encoding='utf-8') as stream:
        for line in stream:
            parts=line.rstrip('\n').split('\t')
            if len(parts)==3:
                yield parts

def inventories(path, lemmas):
    words={}
    for lemma,form,tag in rows(path):
        if lemma in lemmas:
            words.setdefault(lemma,{}).setdefault(form,[]).append(tag)
    return words

def bundled():
    return json.loads(CATALOG.read_text())['words']

def lookup(words, spelling):
    return [(lemma,tag) for lemma,forms in words.items() for tag in forms.get(spelling,[])]

def deck_groups(directory):
    seed=directory/'seed/state.json'
    if not seed.is_file():
        return []
    state=json.loads(seed.read_text())
    groups=[]
    for mapping in state['decks'].values():
        deck='clinical-deck' if len(mapping)==9 else 'mixed-deck'
        for revision in sorted({row['revision'] for row in mapping.values()}):
            proposal=state['revisions'][revision]['proposal']
            request=state['requests'][proposal['request']]
            for family in proposal['families']:
                groups.append(dict(**{k:request[k] for k in ('lemma','form','sense','features','pos')},
                                   contrast=family['alternative'],source=state['sources'][family['source']],
                                   deck=deck,numbers=sorted(row['number'] for row in mapping.values() if row['revision']==revision)))
    return groups

def serve(path,port):
    class Handler(SimpleHTTPRequestHandler):
        def do_GET(self):
            url=urlsplit(self.path)
            if url.path!='/api/analysis':
                return super().do_GET()
            query=parse_qs(url.query).get('word',[''])[0]
            if not query or len(query)>100:
                return self.send_error(400)
            lemmas={lemma for lemma,form,_ in rows(path) if query in (lemma,form)}
            result=json.dumps(inventories(path,lemmas),ensure_ascii=False).encode()
            self.send_response(200)
            self.send_header('Content-Type','application/json; charset=utf-8')
            self.send_header('Content-Length',str(len(result)))
            self.end_headers()
            self.wfile.write(result)
    server=HTTPServer(('127.0.0.1',port),partial(Handler,directory=str(ROOT/'demo/listening-paths')))
    print('Vocabulary player at http://127.0.0.1:'+str(server.server_port),flush=True)
    server.serve_forever()

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('database',type=Path)
    parser.add_argument('--build-sample',action='store_true')
    parser.add_argument('--port',type=int,default=8765)
    args=parser.parse_args()
    if args.build_sample:
        CATALOG.write_text(json.dumps(dict(edition=EDITION,words=inventories(args.database,SEEDS)),ensure_ascii=False,indent=2)+'\n')
    else:
        serve(args.database,args.port)
