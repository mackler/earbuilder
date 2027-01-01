"""`vocab author-slice`: every form of a slice of a word, with one request budget and one combined report.

Each form is authored as `author-form` authors it (author_form.author_unit); the records stay per form
under STORE/authoring/<lemma>/<spelling>/, so frozen records and caches behave alike. The forms share one
deadline, counted from the clock's first reading.
"""
import time
from functools import reduce

import author_form
import author_report
import request_log
import slices
from author_form import Stop


def selected(lexical, name):
    """The slice's (unit, tag) pairs; Stop for an unknown slice or a paradigm without its forms."""
    forms = slices.slice_forms(lexical.paradigm, name)
    if isinstance(forms, slices.UnknownSlice):
        raise Stop('unknown slice %s; known: %s' % (forms.name, ', '.join(slices.SLICES)))
    if isinstance(forms, slices.NoForms):
        raise Stop('the morphology has no %s forms of %s' % (slices.DESCRIPTIONS[forms.name], forms.lemma))
    return forms


def run(a, state, home, clock=time.monotonic):
    """The combined report of the slice, saved with each form's report under STORE/reports; Stop for a stop."""
    start = clock()
    lexical = author_form.lexical_inputs(a)
    forms = selected(lexical, a.slice)
    sentences = author_form.sentence_inputs(a, state, lexical)
    agent_budget, render_budget = author_form.budgets(a, start, clock)
    lemma = lexical.paradigm.lemma
    results = request_log.logged(
        home, lemma, 'author-slice', a.slice, author_form.this_run(), request_log.prior_spellings(home, lemma),
        lambda: reduce(lambda earlier, form: earlier + (author_form.author_unit(
            lexical, sentences, form[0], form[1], home, agent_budget, tuple(r.calls for r in earlier),
            row_tags=slices.slice_tags(form[0], a.slice)),), forms, ()),
        lambda done: tuple(c for r in done for c in r.calls))
    render_deferred = publish(a, home, lexical, results, render_budget) if a.publish else False
    reports = tuple(author_form.form_report(lexical, r, render_deferred, r.unit.spelling) for r in results)
    for report in reports:
        author_form.save_report(home, report)
    combined = author_report.slice_report(a.lemma, a.slice, lexical.meta, reports,
                                          tuple(c for r in results for c in r.calls),
                                          any(r.deferred for r in results), render_deferred)
    author_form.write_json(home / 'reports' / ('%s-%s.json' % (a.lemma, a.slice)), combined)
    return combined



def publish(a, home, lexical, results, render_budget):
    """One staged publication of every form's plans, admitted receipts and coverage rows; whether it was deferred."""
    coverage = author_form.publication_coverage(
        lexical, dict(results[0].coverage, rows=[row for r in results for row in r.coverage['rows']]))
    done = tuple(m for r in results for m in r.done)
    return author_form.publish(a, home, done, coverage, render_budget)['renderDeferred']
