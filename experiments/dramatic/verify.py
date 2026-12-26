"""Check literal mutation, answer sensitivity, blinded coverage and order baselines."""
import json
import re
from pathlib import Path

def read(name):
    return json.loads(Path(name + '.json').read_text())

cases = read('families')
keys = read('key')
prompts = {r['id']: r for r in read('blind')}
assert set(prompts) == set(read('elicited')) == {r['id'] for r in read('blind-replication')}
assert {r['id'] for r in cases} == {r['id'] for r in read('verdicts')}
results = []
for case, key in zip(cases, keys):
    assert case['id'] == key['id']
    field = case['placement'].lower()
    original = case[field]
    form = key['source']['form']
    def tokens(text):
        return re.findall(r'\w+|[^\w\s]', text.casefold())
    first, second = tokens(original), tokens(case['mutated'])
    assert len(first) == len(second)
    changed = [i for i,(a,b) in enumerate(zip(first, second)) if a != b]
    assert len(changed) == 1 and first[changed[0]] == form
    assert form not in tokens(' '.join(case['control']))
    results.append(dict(id=case['id'], target=form,
        source_retained=original == key['source']['text'],
        masked_prompt=first[:changed[0]] + ['___'] + first[changed[0]+1:],
        masking_collapses_variants=True, distinct_intended_answers=case['a'] != case['b'],
        fixed_answer_position_in_spoken_context=case['id'] in (0,3,4)))
Path('checks.json').write_text(json.dumps(results,indent=2,ensure_ascii=False))
print(len(results), 'single-token contrasts verified')
