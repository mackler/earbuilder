"""The deck writers' entry points keep one lock template: their whole work runs inside one `with deck_lock(NAME):`.

The runtime probes (publishing.py, voice_preview.py) show that the lock is held at each read and write; this
check keeps every entry point in the shape that makes that so. The template is finite and is not widened: a
refused entry point is rewritten into it.
"""
import ast
import unittest
from pathlib import Path

BUILDER = Path(__file__).resolve().parents[1]
LOCK_MODULE = 'scaffold.locking'
ENTRY_POINTS = (('vocab', 'sequence_refresh'), ('scaffold/install_voice.py', 'install'),
                ('scaffold/synthesize.py', 'main'), ('scaffold/publish.py', 'publish'))


def plain_value(node):
    """Whether an assigned value holds only names, constants, subscripts, tuples and calls of Path or .resolve."""
    if isinstance(node, (ast.Name, ast.Constant)):
        return True
    if isinstance(node, ast.Subscript):
        return plain_value(node.value) and plain_value(node.slice)
    if isinstance(node, ast.Tuple):
        return all(plain_value(e) for e in node.elts)
    if isinstance(node, ast.Call) and not node.keywords:
        func = node.func
        if isinstance(func, ast.Name) and func.id == 'Path':
            return all(plain_value(a) for a in node.args)
        if isinstance(func, ast.Attribute) and func.attr == 'resolve' and not node.args:
            return plain_value(func.value)
    return False


def assigned_names(target):
    """The names an assignment target binds, or None when it is not a name or a tuple of names."""
    if isinstance(target, ast.Name):
        return [target.id]
    if isinstance(target, ast.Tuple) and all(isinstance(e, ast.Name) for e in target.elts):
        return [e.id for e in target.elts]
    return None


def lock_bindings(tree):
    """Every statement in tree that binds the name deck_lock, with whether it is `from scaffold.locking import deck_lock`."""
    found = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                if (alias.asname or alias.name.split('.')[0]) == 'deck_lock':
                    found.append(isinstance(node, ast.ImportFrom) and node.module == LOCK_MODULE
                                 and alias.name == 'deck_lock' and alias.asname is None)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.name == 'deck_lock':
            found.append(False)
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store) and node.id == 'deck_lock':
            found.append(False)
        elif isinstance(node, ast.arg) and node.arg == 'deck_lock':
            found.append(False)
    return found


def lock_template_problems(function, module):
    """The ways function (an ast.FunctionDef of module) departs from the lock template; [] when it fits.

    The template: an optional docstring; imports and assignments to names of plain values; exactly one
    `with deck_lock(NAME):` of one item, NAME a parameter or an assigned name; nothing after it.
    """
    problems = []
    body = list(function.body)
    if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) \
            and isinstance(body[0].value.value, str):
        body = body[1:]
    args = function.args
    bound = {a.arg for a in [*args.posonlyargs, *args.args, *args.kwonlyargs]}
    bound |= {a.arg for a in (args.vararg, args.kwarg) if a is not None}
    while body and not isinstance(body[0], ast.With):
        statement = body.pop(0)
        if isinstance(statement, (ast.Import, ast.ImportFrom)):
            continue
        if isinstance(statement, ast.Assign):
            names = [assigned_names(t) for t in statement.targets]
            if any(n is None for n in names):
                problems.append('line %d: an assignment to something other than names' % statement.lineno)
            elif not plain_value(statement.value):
                problems.append('line %d: an assigned value that is not plain' % statement.lineno)
            else:
                bound |= {n for ns in names for n in ns}
            continue
        problems.append('line %d: a %s before the lock' % (statement.lineno, type(statement).__name__))
    if not body:
        return problems + ['no `with deck_lock(...)` statement']
    lock, rest = body[0], body[1:]
    if rest:
        problems.append('line %d: a statement after the lock' % rest[0].lineno)
    if len(lock.items) != 1:
        problems.append('line %d: a with statement of %d items' % (lock.lineno, len(lock.items)))
    else:
        item = lock.items[0]
        call = item.context_expr
        if item.optional_vars is not None:
            problems.append('line %d: the lock is bound with as' % lock.lineno)
        if not (isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id == 'deck_lock'):
            problems.append('line %d: the with statement does not call deck_lock' % lock.lineno)
        elif call.keywords or len(call.args) != 1 or not isinstance(call.args[0], ast.Name):
            problems.append('line %d: deck_lock takes one name' % lock.lineno)
        elif call.args[0].id not in bound:
            problems.append('line %d: deck_lock takes %s, which is neither a parameter nor assigned before'
                            % (lock.lineno, call.args[0].id))
    bindings = lock_bindings(module)
    if not bindings:
        problems.append('deck_lock is not imported from %s' % LOCK_MODULE)
    elif not all(bindings):
        problems.append('deck_lock is bound by something other than `from %s import deck_lock`' % LOCK_MODULE)
    return problems


def parsed(relative):
    return ast.parse((BUILDER / relative).read_text(encoding='utf-8'), filename=relative)


def function_named(module, name):
    found = [n for n in module.body if isinstance(n, ast.FunctionDef) and n.name == name]
    return found[0] if len(found) == 1 else None


def is_main_guard(node):
    test = getattr(node, 'test', None)
    return isinstance(node, ast.If) and isinstance(test, ast.Compare) and isinstance(test.left, ast.Name) \
        and test.left.id == '__name__' and len(test.comparators) == 1 \
        and isinstance(test.comparators[0], ast.Constant) and test.comparators[0].value == '__main__'


def entry_problems(relative, name):
    module = parsed(relative)
    function = function_named(module, name)
    if function is None:
        return ['%s: no single top-level function %s' % (relative, name)]
    return ['%s %s: %s' % (relative, name, p) for p in lock_template_problems(function, module)]


def refresh_branch_problems(module):
    """handle's sequence-refresh branch in vocab must be exactly `return sequence_refresh(...)`."""
    handle = function_named(module, 'handle')
    if handle is None:
        return ['vocab: no function handle']
    branches = [n for n in ast.walk(handle) if isinstance(n, ast.If) and isinstance(n.test, ast.Compare)
                and any(isinstance(c, ast.Constant) and c.value == 'sequence-refresh' for c in n.test.comparators)]
    if len(branches) != 1:
        return ['vocab: %d sequence-refresh branches in handle' % len(branches)]
    body = branches[0].body
    ok = len(body) == 1 and isinstance(body[0], ast.Return) and isinstance(body[0].value, ast.Call) \
        and isinstance(body[0].value.func, ast.Name) and body[0].value.func.id == 'sequence_refresh'
    return [] if ok else ['vocab: the sequence-refresh branch is not exactly `return sequence_refresh(...)`']


def main_guard_problems(module):
    """synthesize.py's `if __name__ == '__main__':` block must be exactly `main(sys.argv[1:])`."""
    guards = [n for n in module.body if is_main_guard(n)]
    if len(guards) != 1:
        return ['synthesize.py: %d main guards' % len(guards)]
    body = guards[0].body
    ok = len(body) == 1 and not guards[0].orelse and isinstance(body[0], ast.Expr) \
        and ast.dump(body[0].value) == ast.dump(ast.parse('main(sys.argv[1:])', mode='eval').body)
    return [] if ok else ['synthesize.py: the main guard is not exactly `main(sys.argv[1:])`']


def checked(source):
    module = ast.parse('from scaffold.locking import deck_lock\n' + source)
    return lock_template_problems(module.body[1], module)


class Checker(unittest.TestCase):
    """Each counter-form is refused; the controls are admitted."""
    def refuse(self, source, module=None):
        self.assertTrue(checked(source) if module is None else
                        lock_template_problems(ast.parse(module).body[-1], ast.parse(module)), source)

    def test_statement_after_the_with(self):
        self.refuse('def f(deck):\n    with deck_lock(deck):\n        pass\n    print(deck)\n')

    def test_write_before_the_with(self):
        self.refuse("def f(deck):\n    (deck/'audio.json').write_text('{}')\n    with deck_lock(deck):\n        pass\n")

    def test_if_around_the_with(self):
        self.refuse('def f(deck):\n    if deck:\n        with deck_lock(deck):\n            pass\n')

    def test_renamed_lock(self):
        self.refuse('', 'from scaffold.locking import deck_lock as lock\n'
                        'def f(deck):\n    with lock(deck):\n        pass\n')

    def test_lock_rebound_in_the_module(self):
        self.refuse('', 'from scaffold.locking import deck_lock\nfrom elsewhere import other as deck_lock\n'
                        'def f(deck):\n    with deck_lock(deck):\n        pass\n')

    def test_lock_on_an_expression(self):
        self.refuse('def f(deck):\n    with deck_lock(Path(deck)):\n        pass\n')

    def test_assignment_calling_open(self):
        self.refuse("def f(deck):\n    text = open(deck)\n    with deck_lock(deck):\n        pass\n")

    def test_two_locks(self):
        self.refuse('def f(deck):\n    with deck_lock(deck):\n        pass\n    with deck_lock(deck):\n        pass\n')

    def test_unbound_name(self):
        self.refuse('def f(deck):\n    with deck_lock(other):\n        pass\n')

    def test_no_lock(self):
        self.refuse('def f(deck):\n    pass\n')

    def test_publish_shape_admitted(self):
        self.assertEqual(checked(
            'def publish(deck, store, lemma):\n    """Doc."""\n'
            '    deck, store = Path(deck).resolve(), Path(store)\n'
            '    with deck_lock(deck):\n        return locked(deck, store, lemma)\n'), [])

    def test_main_shape_admitted(self):
        self.assertEqual(checked(
            'def main(argv):\n    """Doc."""\n    import json\n    bundle = Path(argv[0])\n'
            '    with deck_lock(bundle):\n        json.dumps(bundle)\n'), [])


class EntryPoints(unittest.TestCase):
    def test_every_writer_fits_the_template(self):
        problems = [p for relative, name in ENTRY_POINTS for p in entry_problems(relative, name)]
        problems += refresh_branch_problems(parsed('vocab')) + main_guard_problems(parsed('scaffold/synthesize.py'))
        self.assertEqual(problems, [])


if __name__ == '__main__':
    unittest.main()
