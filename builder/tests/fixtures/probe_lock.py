#!/usr/bin/env python3
"""`probe_lock.py DECK LOG VOCAB ARG...`: run VOCAB, recording into LOG whether the deck lock is held at each
read and write of a file directly inside DECK.

recording(deck, log) wraps pathlib.Path.read_text and Path.write_text. For every call on a file directly inside
deck it runs a probe process, which tries a non-blocking exclusive flock on the deck directory and exits 1 when
that would block, and appends `read NAME held`, `read NAME free`, `write NAME held` or `write NAME free` to log.
A test fixture for the deck lock of the deck writers.
"""
import contextlib
import pathlib
import runpy
import subprocess
import sys
from pathlib import Path

PROBE = ('import fcntl,os,sys\n'
         'fd=os.open(sys.argv[1],os.O_RDONLY)\n'
         'try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)\n'
         'except BlockingIOError:sys.exit(1)\n')


def held(deck):
    return subprocess.run([sys.executable, '-c', PROBE, str(deck)]).returncode == 1


@contextlib.contextmanager
def recording(deck, log):
    deck = Path(deck).resolve()
    real_read, real_write = pathlib.Path.read_text, pathlib.Path.write_text

    def note(kind, path):
        target = Path(path).resolve()
        if target.parent == deck:
            log.append('%s %s %s' % (kind, target.name, 'held' if held(deck) else 'free'))

    def read_text(self, *args, **kw):
        note('read', self)
        return real_read(self, *args, **kw)

    def write_text(self, *args, **kw):
        note('write', self)
        return real_write(self, *args, **kw)

    pathlib.Path.read_text, pathlib.Path.write_text = read_text, write_text
    try:
        yield log
    finally:
        pathlib.Path.read_text, pathlib.Path.write_text = real_read, real_write


class FileLog(list):
    """A list whose every appended line is also appended to a file at once."""

    def __init__(self, path):
        super().__init__()
        self.path = Path(path)

    def append(self, line):
        super().append(line)
        with open(self.path, 'a', encoding='utf-8') as f:
            f.write(line + '\n')


if __name__ == '__main__':
    deck, log, vocab, args = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
    sys.argv = [vocab, *args]
    sys.path[0] = str(Path(vocab).resolve().parent)  # as `python3 VOCAB` would have it
    with recording(deck, FileLog(log)):
        runpy.run_path(vocab, run_name='__main__')
