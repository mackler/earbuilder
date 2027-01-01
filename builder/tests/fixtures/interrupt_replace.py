#!/usr/bin/env python3
"""`interrupt_replace.py DECK NAME VOCAB ARG...`: run VOCAB with one injected os.replace failure.

The first os.replace whose destination inside DECK is named NAME raises OSError(EIO); for NAME `media`,
the first destination under DECK/media does. Every other call, and every later one, is the real os.replace.
A test fixture for an interrupted publication commit.
"""
import errno
import os
import runpy
import sys
from pathlib import Path

deck, name, vocab, args = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3], sys.argv[4:]
real = os.replace
fired = []


def matches(dst):
    target = Path(dst).resolve()
    if name == 'media':
        return (deck / 'media') in target.parents
    return target.parent == deck and target.name == name


def replace(src, dst, **kw):
    if not fired and matches(dst):
        fired.append(dst)
        raise OSError(errno.EIO, 'injected failure', str(dst))
    return real(src, dst, **kw)


os.replace = replace
sys.argv = [vocab, *args]
sys.path[0] = str(Path(vocab).resolve().parent)  # as `python3 VOCAB` would have it
runpy.run_path(vocab, run_name='__main__')
