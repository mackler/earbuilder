"""The canned author-slice scenario for písať's past-tense, imperative and transgressive forms.

Every sentence is a synthetic test fixture. With --sense 1 --sense 2 and these replies the fake agents give every
form of the slice a draft for both meanings, each modified from a dictionary example (ADR-008). The fake Claude
Code passes every judgment, so every group is admitted.
"""
import json
import subprocess
import sys

import authoring_scenario as sc
import slice_scenario as ss

LEMMA, SLICE = 'písať', 'past-imperative-transgressive'
# (spelling, tags, subject, contrast form of čítať), in slice order.
FORMS = (('písal', ('VLesai+', 'VLesam+', 'VLesbi+', 'VLesbm+', 'VLesci+', 'VLescm+'), 'Otec', 'čítal'),
         ('písala', ('VLesaf+', 'VLesbf+', 'VLescf+'), 'Babka', 'čítala'),
         ('písalo', ('VLesan+', 'VLesbn+', 'VLescn+'), 'Dieťa', 'čítalo'),
         ('písali', ('VLepah+', 'VLepbh+', 'VLepcf+', 'VLepci+', 'VLepcm+', 'VLepcn+', 'VLepco+'), 'Deti', 'čítali'),
         ('píš', ('VMesb+',), 'Teraz', 'čítaj'),
         ('píšme', ('VMepa+',), 'Teraz', 'čítajme'),
         ('píšte', ('VMepb+',), 'Teraz', 'čítajte'),
         ('píšuc', ('VHe+',), 'Babka sedí,', 'čítajúc'))
SPELLINGS = tuple(f[0] for f in FORMS)
REPRESENTATIVE = {spelling: sorted(tags)[0] for spelling, tags, _, _ in FORMS}


def form_rows(forms):
    """The morphology rows of the given FORMS entries and of their čítať contrasts, which carry the same tags."""
    return (tuple(('písať', s, t) for s, tags, _, _ in forms for t in tags) +
            tuple(('čítať', c, t) for _, tags, _, c in forms for t in tags))


BASE_ROWS = ((('písať', 'písať', 'VIe+'),) + tuple(('písať', s, t) for s, t, _, _ in ss.PRESENT) +
             (('čítať', 'čítať', 'VIe+'),) + tuple(('čítať', c, t) for _, t, _, c in ss.PRESENT))
NEGATED = (('písať', 'nepísal', 'VLesam-'),)
ROWS = BASE_ROWS + NEGATED + form_rows(FORMS)
NO_FORMS_ROWS = BASE_ROWS
# Three plans instead of eight, so that publication through the production encoders stays short.
PUBLISH_ROWS = BASE_ROWS + NEGATED + form_rows(tuple(f for f in FORMS if f[0] in ('písal', 'píš', 'píšuc')))
# písal alone: each meaning publishes one plan.
PISAL_ROWS = BASE_ROWS + NEGATED + form_rows(tuple(f for f in FORMS if f[0] == 'písal'))
# No candidate carries a slice form exactly (closeness 0).
TREEBANK = '''# sent_id = syn-later-slice-1
# text = Otec píše list.
1\tOtec\totec\tNOUN\tSSms1\t_\t2\tnsubj\t_\t_
2\tpíše\tpísať\tVERB\tVKesc+\t_\t0\troot\t_\t_
3\tlist\tlist\tNOUN\tSSis4\t_\t2\tobj\t_\t_
4\t.\t.\tPUNCT\tZ\t_\t2\tpunct\t_\t_
'''


def draft_reply(form, number):
    """A draft of form for meaning number, modified from that meaning's dictionary example (ADR-008)."""
    _, _, subject, contrast = next(f for f in FORMS if f[0] == form)
    original, said = ss.SOURCES[number]
    edit = {'from': said, 'to': subject + ' ' + form, 'reason': 'another form of the word, the meaning kept'}
    final = original.replace(said, edit['to'])
    basis = dict(kind='modified', source_id=sc.source_id(number, original), closeness=1, edits=[edit], setAside=[])
    value = dict(status='draft', sequence=ss.sequence(form, contrast, final, subject), contrastLemma='čítať', basis=basis)
    return 'Here is the draft.\n```json\n' + json.dumps(value, ensure_ascii=False) + '\n```\n'


def replies():
    """Drafts for meanings 1 and 2 of every form of the slice, in meaning order; every judgment passes."""
    return {'draft ' + s: [draft_reply(s, '1'), draft_reply(s, '2')] for s in SPELLINGS}


def write_inputs(directory, rows=ROWS):
    return sc.write_inputs(directory, rows=rows, treebank_text=TREEBANK, table=replies())


environment = sc.environment


def author_slice(store, inputs, *extra, env=None, senses_file=sc.SENSES):
    """Run the real builder/vocab author-slice for this slice; the CompletedProcess."""
    argv = [sys.executable, str(sc.BUILDER / 'vocab'), '--home', str(store), 'author-slice', LEMMA, SLICE,
            '--senses', str(senses_file), '--morphology', str(inputs['morphology']),
            '--treebank', str(inputs['treebank']), *extra]
    return subprocess.run(argv, capture_output=True, text=True, env=env or environment(inputs))


def author_form(store, inputs, form, tag, *extra, env=None, senses_file=sc.SENSES):
    """Run the real builder/vocab author-form for písať's form and tag; the CompletedProcess."""
    argv = [sys.executable, str(sc.BUILDER / 'vocab'), '--home', str(store), 'author-form', LEMMA, form, tag,
            '--senses', str(senses_file), '--morphology', str(inputs['morphology']),
            '--treebank', str(inputs['treebank']), *extra]
    return subprocess.run(argv, capture_output=True, text=True, env=env or environment(inputs))
