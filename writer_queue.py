"""FIFO admission for local writers. Tickets contain no research data."""
from contextlib import contextmanager
from pathlib import Path
import math
import os
import re
import stat
import tempfile
import time

if os.name != 'nt':
    import fcntl


DEFAULT_WAIT = 600
_NAME = re.compile(r'writer-([0-9]{20})-[a-z0-9_]+\.ticket')


def validate_wait(wait):
    if isinstance(wait, (int, float)) and not isinstance(wait, bool):
        try:
            if 0 <= wait and math.isfinite(wait):
                return wait
        except OverflowError:
            pass
    raise ValueError('等待时间必须是非负有限秒数')


def _live(path):
    info = path.lstat()
    if (not stat.S_ISREG(info.st_mode) or info.st_size or info.st_nlink != 1
            or getattr(info, 'st_file_attributes', 0) & 0x400):
        return False
    if os.name == 'nt':
        # A Windows delete-on-close ticket denies ordinary read opens.
        try:
            with path.open('rb'):
                return False
        except PermissionError:
            return True

    # A crashed POSIX process can leave an empty file, but loses its lock.
    # Shared probes do not cause other readers to count a stale ticket.
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        if not os.path.samestat(info, os.fstat(fd)):
            return False
        try:
            fcntl.flock(fd, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
        return False
    finally:
        os.close(fd)


def _line(folder):
    live = []
    for path in folder.glob('writer-*.ticket'):
        if _NAME.fullmatch(path.name):
            try:
                if _live(path):
                    live.append(path.name)
            except FileNotFoundError:
                pass  # The writer just left.
    return sorted(live)


def count(folder):
    """Number of active or waiting tickets at the time of the scan."""
    return len(_line(Path(folder)))


def _join(folder, lock):
    with lock('writer-admission') as admitted:
        if not admitted:
            return None
        line = _line(folder)
        number = int(_NAME.fullmatch(line[-1])[1]) + 1 if line else 1
        ticket = tempfile.NamedTemporaryFile(
            dir=folder, prefix=f'writer-{number:020d}-', suffix='.ticket')
        if os.name != 'nt':
            try:
                fcntl.flock(ticket, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                # A simultaneous status probe saw the newly created file.
                ticket.close()
                return None
            except BaseException:
                ticket.close()
                raise
        return ticket


def _again(deadline):
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        return False
    time.sleep(min(.05, remaining))
    return time.monotonic() < deadline


@contextmanager
def turn(folder, lock, wait=DEFAULT_WAIT):
    """Attempt both writer locks in ticket order, releasing admission before waiting."""
    folder = Path(folder)
    deadline = time.monotonic() + validate_wait(wait)
    while (ticket := _join(folder, lock)) is None:
        if not _again(deadline):
            yield False
            return
    with ticket:
        name = Path(ticket.name).name
        while True:
            if _line(folder)[:1] == [name]:
                with lock('register') as registered:
                    if registered:
                        with lock('research') as free:
                            if free:
                                yield True
                                return
            if not _again(deadline):
                break
    yield False
