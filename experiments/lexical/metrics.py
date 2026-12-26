"""Count populations and arms separately before deduplicating generated pairs."""
from collections import Counter
from pathlib import Path
import json

def load(name):
    return json.loads(Path('evidence', name+'.json').read_text())

metrics={}
for population in ('primary','enriched'):
    for arm in ('source-first','contrast-first'):
        targets=[r for r in load('targets') if (r['population'],r['arm'])==(population,arm)]
        trials=[r for r in load('attempts') if (r['population'],r['arm'])==(population,arm)]
        passed=[r for r in trials if 'mutated' in r and r['status'].startswith('compatible')]
        metrics[population+' '+arm]=dict(targets=len(targets),attested=sum(bool(r['retrieved']) for r in targets),
            token_hits=sum(r['retrieved'] for r in targets),unique_sentences=len({x for r in targets for x in r['retrieved_sentences']}),
            selected_anchors=len({x for r in targets for x in r['selected']}),attempts=len(trials),
            tag_and_span=sum('mutated' in r for r in trials),formal_families=len(passed),
            producing_anchors=len({r['locator'] for r in passed}),producing_targets=len({r['word'] for r in passed}),
            dictionary_sense_ids=sum(len(r['senses']) for r in targets),
            relation_ids=sum(len(r['relations']) for r in targets))
Path('evidence/metrics.json').write_text(json.dumps(metrics,indent=2)+'\n')
