"""The canned author-slice scenario for písať's present tense. Every sentence is a synthetic test fixture.

With --sense 1 --sense 2 and these replies the fake agents give every present form a draft for both
meanings: píše verbatim from the dictionary examples, the other forms modified from them (ADR-008). The
fake Claude Code passes every judgment, so every group is admitted.
"""
import json
import subprocess
import sys
from pathlib import Path

import authoring_scenario as sc

LEMMA, SLICE = 'písať', 'present'
# (spelling, tag, subject, contrast form of čítať), in person/number order.
PRESENT = (('píšem', 'VKesa+', 'Ja', 'čítam'), ('píšeš', 'VKesb+', 'Ty', 'čítaš'), ('píše', 'VKesc+', 'Babka', 'číta'),
           ('píšeme', 'VKepa+', 'My', 'čítame'), ('píšete', 'VKepb+', 'Vy', 'čítate'),
           ('píšu', 'VKepc+', 'Deti', 'čítajú'))
SPELLINGS = tuple(p[0] for p in PRESENT)
ROWS = ((('písať', 'písať', 'VIe+'),) + tuple(('písať', s, t) for s, t, _, _ in PRESENT) +
        (('písať', 'písal', 'VLesam+'), ('písať', 'nepísať', 'VIe-'), ('čítať', 'čítať', 'VIe+')) +
        tuple(('čítať', c, t) for _, t, _, c in PRESENT))
NO_PRESENT_ROWS = (('písať', 'písať', 'VIe+'), ('písať', 'písal', 'VLesam+'), ('čítať', 'čítať', 'VIe+'))
TREEBANK = '''# sent_id = syn-slice-1
# text = Otec písal list.
1\tOtec\totec\tNOUN\tSSms1\t_\t2\tnsubj\t_\t_
2\tpísal\tpísať\tVERB\tVLesam+\t_\t0\troot\t_\t_
3\tlist\tlist\tNOUN\tSSis4\t_\t2\tobj\t_\t_
4\t.\t.\tPUNCT\tZ\t_\t2\tpunct\t_\t_
'''
# The dictionary example each meaning's drafts start from: (text, its subject and verb).
SOURCES = {'1': ('Babka píše pomaly.', 'Babka píše'), '2': ('Brat píše úlohu.', 'Brat píše')}


def sequence(form, contrast, final, subject):
    def step(text, derivation):
        return dict(text=text, contrast=text.replace(form, contrast), derivation=derivation,
                    meaning='to write', contrastMeaning='to read')

    def pair(statement, question, answers, context):
        return dict(statement=statement, variant=statement.replace(form, contrast), question=question,
                    answers=answers, image='', context=context)

    def group(level, statement):
        return dict(level=level, derivation='Short teaching adaptation' if level == 'short' else 'Published wording',
                    controlPurpose='General unrelated control: a different activity, answered by listening.',
                    pairs=[pair(statement, 'Vzniká nový text?', ['Áno.', 'Nie.'], '0'),
                           pair(statement, 'Je text už hotový?', ['Nie.', 'Áno.'], '1')],
                    control=dict(statement='Otec varí obed.', question='Varí otec obed?', answer='Áno.', image=''))
    words = final.rstrip('.').split()
    at = words.index(form)
    middle = ' '.join(words[at:at + 2])
    return dict(name='write', form=form, contrast=contrast, meaning='to write', contrastMeaning='to read',
                steps=[step(form, 'The isolated form.'), step(middle, 'Add a word.'), step(final, 'The whole sentence.')],
                groups=[group('short', subject + ' ' + form + ' list.'), group('authentic', final)])


def draft_reply(form, number):
    _, _, subject, contrast = next(p for p in PRESENT if p[0] == form)
    original, said = SOURCES[number]
    sid = sc.source_id(number, original)
    if form == 'píše':
        final, basis = original, dict(kind='verbatim', source_id=sid, setAside=[])
    else:
        edit = dict(zip(('from', 'to', 'reason'), (said, subject + ' ' + form, 'another person and number, the meaning kept')))
        final = original.replace(said, edit['to'])
        basis = dict(kind='modified', source_id=sid, closeness=1, edits=[edit], setAside=[])
    value = dict(status='draft', sequence=sequence(form, contrast, final, subject), contrastLemma='čítať', basis=basis)
    return 'Here is the draft.\n```json\n' + json.dumps(value, ensure_ascii=False) + '\n```\n'


def replies():
    """Drafts for meanings 1 and 2 of every present form, in meaning order; every judgment passes."""
    return {'draft ' + form: [draft_reply(form, '1'), draft_reply(form, '2')] for form in SPELLINGS}


def write_inputs(directory, rows=ROWS):
    return sc.write_inputs(directory, rows=rows, treebank_text=TREEBANK, table=replies())


environment = sc.environment


def author_slice(store, inputs, *extra, env=None, senses_file=sc.SENSES):
    """Run the real builder/vocab author-slice; the CompletedProcess."""
    argv = [sys.executable, str(sc.BUILDER / 'vocab'), '--home', str(store), 'author-slice', LEMMA, SLICE,
            '--senses', str(senses_file), '--morphology', str(inputs['morphology']),
            '--treebank', str(inputs['treebank']), *extra]
    return subprocess.run(argv, capture_output=True, text=True, env=env or environment(inputs))
