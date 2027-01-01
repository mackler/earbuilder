"""An exclusive lock on a deck directory, held by every command that reads a deck and then rewrites it."""
import contextlib
import fcntl
import os


@contextlib.contextmanager
def deck_lock(deck):
    """An exclusive lock on the deck directory itself, held while the block runs; another writer waits.

    The lock is on the directory, so it leaves no file in the checkout. An flock lock belongs to an open file
    description, so a process that takes it again while holding it waits for ever: no writer nests it.
    """
    fd = os.open(deck, os.O_RDONLY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)
