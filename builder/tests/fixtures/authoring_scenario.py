"""The canned author-form scenario for písať's infinitive. Every sentence is a synthetic test fixture.

With these replies the fake agents give: sense 1 exhausted (three unparsable
judgments in each group), sense 2 abstained, senses 3 and 4 admitted from a
verbatim dictionary example, and sense 5 admitted from a modified one (ADR-008).
"""
import json
import lzma
import os
import subprocess
import sys
from pathlib import Path

FIX = Path(__file__).resolve().parent
BUILDER = FIX.parents[1]
sys.path.insert(0, str(BUILDER))
import web_sources  # noqa: E402

SENSES = FIX / 'senses' / 'pisat-synthetic.json'
LEMMA, FORM, TAG = 'písať', 'písať', 'VIe+'
ROWS = (('písať', 'písať', 'VIe+'), ('písať', 'píše', 'VKesc+'), ('písať', 'píšu', 'VKepc+'),
        ('písať', 'nepísať', 'VIe-'), ('čítať', 'čítať', 'VIe+'), ('čítať', 'číta', 'VKesc+'))
# Named as the UD dev split, so its provenance comes from builder/source-data.json.
TREEBANK_NAME = 'sk_snk-ud-dev.conllu'
TREEBANK = '''# sent_id = syn-tb-1
# text = Mama píše list.
1\tMama\tmama\tNOUN\tSSfs1\t_\t2\tnsubj\t_\t_
2\tpíše\tpísať\tVERB\tVKesc+\t_\t0\troot\t_\t_
3\tlist\tlist\tNOUN\tSSis4\t_\t2\tobj\t_\t_
4\t.\t.\tPUNCT\tZ\t_\t2\tpunct\t_\t_

# sent_id = syn-tb-2
# text = Otec číta.
1\tOtec\totec\tNOUN\tSSms1\t_\t2\tnsubj\t_\t_
2\tčíta\tčítať\tVERB\tVKesc+\t_\t0\troot\t_\t_
3\t.\t.\tPUNCT\tZ\t_\t2\tpunct\t_\t_
'''
# Final sentences per sense: (source text, final text, edits).
FINALS = {'1': ('Deti sa učia písať perom.', 'Deti sa učia písať perom.', ()),
          '2': ('Brat píše úlohu.', 'Brat chce písať úlohu.',
                (('píše', 'chce písať', 'an infinitive after a modal verb, the meaning kept'),)),
          '3': ('Prestal mi písať.', 'Prestal mi písať.', ()),
          '4': ('Začala písať romány.', 'Začala písať romány.', ()),
          '5': ('Noviny píšu o voľbách.', 'Noviny chcú písať o voľbách.',
                (('píšu', 'chcú písať', 'an infinitive after a modal verb, the meaning kept'),))}


def senses():
    return web_sources.parse_manual_senses(LEMMA, json.loads(SENSES.read_text(encoding='utf-8')))


def source_id(number, text):
    sense = next(s for s in senses() if s.number == number)
    return next(e.id for e in sense.examples if e.text == text)


def sequence(final, name='write'):
    contrast_final = final.replace(FORM, 'čítať')
    def step(text, derivation):
        return dict(text=text, contrast=text.replace(FORM, 'čítať'), derivation=derivation,
                    meaning='to write', contrastMeaning='to read')
    def pair(statement, question, answers, context):
        return dict(statement=statement, variant=statement.replace(FORM, 'čítať'), question=question,
                    answers=answers, image='', context=context)
    def group(level, statement):
        return dict(level=level, derivation='Short teaching adaptation' if level == 'short' else 'Published wording',
                    controlPurpose='General unrelated control: a different activity, answered by listening.',
                    pairs=[pair(statement, 'Vzniká nový text?', ['Áno.', 'Nie.'], '0'),
                           pair(statement, 'Je text už hotový?', ['Nie.', 'Áno.'], '1')],
                    control=dict(statement='Otec varí obed.', question='Varí otec obed?', answer='Áno.', image=''))
    words = final.rstrip('.').split()
    at = words.index(FORM)
    middle = ' '.join(words[at:at + 2] if at + 1 < len(words) else words[at - 1:at + 1])
    return dict(name=name, form=FORM, contrast='čítať', meaning='to write', contrastMeaning='to read',
                steps=[step(FORM, 'The isolated form.'), step(middle, 'Add a word.'), step(final, 'The whole sentence.')],
                groups=[group('short', 'Chcem ' + FORM + '.'), group('authentic', final)])


def draft_reply(number, name='write'):
    original, final, edits = FINALS[number]
    sid = source_id(number, original)
    basis = (dict(kind='verbatim', source_id=sid, setAside=[]) if not edits else
             dict(kind='modified', source_id=sid, closeness=1,
                  edits=[dict(zip(('from', 'to', 'reason'), e)) for e in edits], setAside=[]))
    value = dict(status='draft', sequence=sequence(final, name), contrastLemma='čítať', basis=basis)
    return 'Here is the draft.\n```json\n' + json.dumps(value, ensure_ascii=False) + '\n```\n'


ABSTAIN = '```json\n{"status": "abstain", "reason": "no candidate carries this meaning in the infinitive"}\n```'
PASS = {'fakeJudgment': {}}
BAD = 'this judgment is not json'


def replies(same_name=False):
    """The fake agents' table: drafts in file order, then judgments keyed by level and assessor."""
    name = lambda n: 'write' if same_name else 'write ' + n  # noqa: E731
    table = {'draft písať': [draft_reply('1', name('1')), ABSTAIN, draft_reply('3', name('3')),
                             draft_reply('4', name('4')), draft_reply('5', name('5'))]}
    for level in ('short', 'authentic'):
        for assessor in ('1', '2'):
            table['judgment písať %s %s' % (level, assessor)] = [BAD, PASS]
        table['judgment písať %s 3' % level] = [BAD]
    return table


def write_inputs(directory, rows=ROWS, treebank_text=TREEBANK, table=None):
    """The morphology, treebank and fixture files in directory: {morphology, treebank, fixture, log}.

    rows, treebank_text and table (the fake agents' replies) default to this scenario's."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    morphology = directory / 'morphology.txt.xz'
    with lzma.open(morphology, 'wt', encoding='utf-8') as out:
        for row in rows:
            out.write('\t'.join(row) + '\n')
    treebank = directory / TREEBANK_NAME
    treebank.write_text(treebank_text, encoding='utf-8')
    fixture = directory / 'replies.json'
    fixture.write_text(json.dumps(replies() if table is None else table, ensure_ascii=False), encoding='utf-8')
    return dict(morphology=morphology, treebank=treebank, fixture=fixture, log=directory / 'agent.log')


def environment(inputs, base=None):
    env = dict(base if base is not None else os.environ)
    for k in ('FAKE_AGENT_EXIT', 'FAKE_AGENT_EXIT_PURPOSE', 'FAKE_AGENT_SLEEP', 'FAKE_AGENT_SESSION'):
        env.pop(k, None)
    env.update(VOCAB_CODEX=str(FIX / 'fake_codex.py'), VOCAB_CLAUDE=str(FIX / 'fake_claude.py'),
               FAKE_AGENT_LOG=str(inputs['log']), FAKE_AGENT_FIXTURE=str(inputs['fixture']))
    return env


def redraft(store, *args, env):
    """Run the real builder/vocab redraft; the CompletedProcess."""
    return subprocess.run([sys.executable, str(BUILDER / 'vocab'), '--home', str(store), 'redraft', *args],
                          capture_output=True, text=True, env=env)


def author_form(store, inputs, *extra, env=None, senses_file=SENSES, prefix=()):
    """Run the real builder/vocab author-form; the CompletedProcess. prefix: argv put before builder/vocab."""
    argv = [sys.executable, *prefix, str(BUILDER / 'vocab'), '--home', str(store), 'author-form', LEMMA, FORM, TAG,
            '--senses', str(senses_file), '--morphology', str(inputs['morphology']),
            '--treebank', str(inputs['treebank']), *extra]
    return subprocess.run(argv, capture_output=True, text=True, env=env or environment(inputs))
