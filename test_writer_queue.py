"""Exercise concurrent writers and interrupted publication in disposable installations."""
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest

import writer_queue


def worker(action, card=None):
    """Hard exits deliberately bypass cleanup in the temporary copy."""
    import catalog
    import register

    if action == "hold":
        with catalog.writer(10):
            Path("held").touch()
            sys.stdin.buffer.read(1)
            os._exit(19)
    if action == "legacy":
        with catalog.lock("register") as locked:
            if not locked:
                raise RuntimeError("Cannot acquire the legacy lock")
            Path("held").touch()
            sys.stdin.buffer.read(1)
            catalog.build(wait=0)
        return
    publish = catalog.publish

    def interrupted(dst):
        if action == "before":
            os._exit(21)
        if action == "after":
            publish(dst)
            os._exit(22)
        raise AssertionError(action)

    catalog.publish = interrupted
    register.register(Path(card), wait=10)


class WriterQueue(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.vault = self.root / "vault"
        self.pending = self.vault / "registration-pending.json"
        source = Path(__file__).resolve().parent
        for path in [*source.glob("*.py"), source / "index.tpl"]:
            shutil.copyfile(path, self.root / path.name)
        (self.root / "note.md").write_text("Synthetic note\n", encoding="utf8")
        self.cli("atlas.py", "build", "--wait", "0")

    def card(self, key, title, parents=()):
        claim = dict(id="C1", name="test", statement="sample", scope="fixture",
                     evidence=[dict(kind="paper", source="note.md", line=1)])
        doc = dict(id=key, title=title, summary="sample", limits="fixture", main_claims=[claim],
                   status="draft", verification="none", parent_basis="test",
                   parents=parents, sources=["note.md"])
        name = title + ".json"
        (self.root / name).write_text(json.dumps(doc), encoding="utf8")
        return name

    def records(self):
        uri = (self.vault / "research.db").as_uri() + "?mode=ro"
        with closing(sqlite3.connect(uri, uri=True)) as db:
            return {key: json.loads(doc)["title"]
                    for key, doc in db.execute("select id, doc from studies")}

    def start(self, *args):
        proc = subprocess.Popen([sys.executable, "-B", "-X", "utf8", *args],
                                cwd=self.root, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, encoding="utf8")

        def cleanup():
            if proc.poll() is None:
                proc.kill()
            if not proc.stdout.closed:
                proc.communicate(timeout=10)

        self.addCleanup(cleanup)
        return proc

    def start_worker(self, *args):
        return self.start("-c", "import sys, test_writer_queue as t; t.worker(*sys.argv[1:])", *args)

    def finish(self, proc, code=0):
        stdout, stderr = proc.communicate(timeout=20)
        self.assertEqual(proc.returncode, code, stderr)
        return stdout

    def cli(self, *args, code=0):
        return self.finish(self.start(*args), code)

    def status(self):
        return json.loads(self.cli("atlas.py", "status"))["writers"]

    def wait_for(self, proc, condition):
        deadline = time.monotonic() + 15
        while not condition():
            if proc.poll() is not None:
                self.fail("Worker exited before the expected event: " + proc.communicate()[1])
            if time.monotonic() >= deadline:
                self.fail("Timed out waiting for a writer")
            time.sleep(.02)

    def test_fifo_and_duplicate_revalidation_after_owner_exit(self):
        first = self.card("A-FIRST", "first")
        child = self.card("A-CHILD", "child", ["A-FIRST"])
        duplicate = self.card("A-FIRST", "duplicate")
        # A stale ticket left on disk does not own a lock.
        (self.vault / "writer-00000000000000000001-backup.ticket").touch()
        holder = self.start_worker("hold")
        self.wait_for(holder, (self.root / "held").exists)

        # Preflight reads the current snapshot even while a writer owns the locks.
        self.assertEqual(json.loads(self.cli("register.py", first, "--check")), {"valid": "A-FIRST"})
        self.cli("register.py", first, "--wait", "0", code=2)
        self.cli("register.py", first, "--wait", "0.1", code=2)
        self.assertEqual(writer_queue.count(self.vault), 1)
        for ticket in self.vault.glob("writer-*.ticket"):
            self.assertEqual(ticket.stat().st_size, 0)

        # Observe each ticket before starting the next process. Launch order alone
        # says nothing about the order in which the OS schedules the workers.
        writers = []
        for args in [("register.py", first), ("register.py", child),
                     ("register.py", duplicate), ("atlas.py", "build")]:
            proc = self.start(*args, "--wait", "30")
            writers.append(proc)
            self.wait_for(proc, lambda: writer_queue.count(self.vault) == len(writers) + 1)
        self.assertEqual(self.status()["active_or_waiting"], 5)
        self.assertEqual(self.records(), {})
        self.assertFalse(self.pending.exists())
        self.assertFalse(list((self.vault / "additions").glob("*.json")))

        self.finish(holder, 19)  # Closing stdin triggers an unclean exit.
        for proc, code in zip(writers, (0, 0, 2, 0)):
            self.finish(proc, code)
        self.assertEqual(self.records(), {"A-FIRST": "first", "A-CHILD": "child"})
        self.assertEqual(self.status()["active_or_waiting"], 0)

    def test_legacy_register_owner_does_not_queue_behind_its_waiter(self):
        card = self.card("A-LEGACY", "legacy")
        holder = self.start_worker("legacy")
        self.wait_for(holder, (self.root / "held").exists)
        waiter = self.start("register.py", card, "--wait", "30")
        self.wait_for(waiter, lambda: writer_queue.count(self.vault) == 1)
        self.finish(holder)  # The nested rebuild must finish before the lock is released.
        self.finish(waiter)
        self.assertEqual(self.records(), {"A-LEGACY": "legacy"})
        self.assertEqual(writer_queue.count(self.vault), 0)

    def test_wait_validation(self):
        self.assertEqual(writer_queue.DEFAULT_WAIT, 600)
        card = self.card("A-WAIT", "timing")
        for bad in ("-1", "nan", "inf"):
            with self.subTest(wait=bad):
                self.cli("register.py", card, "--wait", bad, code=2)
        self.assertFalse(self.pending.exists())
        self.cli("register.py", card, "--wait", "0", "--check", code=2)
        self.cli("atlas.py", "status", "--wait", "1", code=2)
        self.cli("atlas.py", "build", "--wait", "inf", code=2)
        self.cli("register.py", card, "--wait", "0")
        self.assertEqual(self.records(), {"A-WAIT": "timing"})

    def test_failed_compilation_or_switch_leaves_no_card(self):
        card = self.card("A-FAIL", "fail")
        before = (self.vault / "research.db").read_bytes()
        for target in ("_compile", "publish"):
            self.cli("-c", """
import catalog, register, sys
from unittest.mock import patch
with patch.object(catalog, sys.argv[1], side_effect=PermissionError):
    try:
        register.register(sys.argv[2], wait=0)
    except PermissionError:
        pass
    else:
        raise AssertionError("Failure not reported")
""", target, card)
            self.assertEqual((self.vault / "research.db").read_bytes(), before)
            self.assertFalse(self.pending.exists())
            self.assertFalse(list(self.vault.glob("research-*.tmp")))
            self.assertFalse((self.vault / "additions/A-FAIL.json").exists())

    def test_derived_file_failures_do_not_undo_publication(self):
        card = self.card("A-RETRY", "retry")
        result = json.loads(self.cli("-c", """
import catalog, display, register, sys
from unittest.mock import patch
original = catalog.atomic
def fail_cache(path, data):
    if path.name in ("A-RETRY.json", "coverage.json"):
        raise PermissionError
    original(path, data)
with patch.object(catalog, "atomic", fail_cache), patch.object(display, "render", side_effect=OSError):
    print(catalog.out(register.register(sys.argv[1])))
""", card))
        self.assertEqual(result["card_error"], "PermissionError")
        self.assertEqual(result["coverage_error"], "PermissionError")
        self.assertEqual(result["render_error"], "OSError")
        self.assertTrue(self.pending.is_file())
        status = json.loads(self.cli("atlas.py", "status"))
        self.assertEqual(status["math"]["studies"], 1)
        self.assertEqual(self.records(), {"A-RETRY": "retry"})
        self.cli("atlas.py", "build")
        self.assertTrue((self.vault / "additions/A-RETRY.json").is_file())
        self.assertFalse(self.pending.exists())

    def test_recovery_never_overwrites_a_conflicting_card(self):
        card = self.card("A-KEEP", "keep")
        self.finish(self.start_worker("after", card), 22)
        dest = self.vault / "additions/A-KEEP.json"
        dest.parent.mkdir(exist_ok=True)
        dest.write_text("{}", encoding="utf8")
        result = self.start("atlas.py", "build", "--wait", "0")
        _, error = result.communicate(timeout=20)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("同编号卡片内容冲突", error)
        self.assertTrue(self.pending.exists())
        self.assertEqual(dest.read_bytes(), b"{}")
        self.assertEqual(self.records(), {"A-KEEP": "keep"})

    def test_crash_before_and_after_snapshot_replacement(self):
        card = self.card("A-SWITCH", "switch")
        saved = self.vault / "additions" / "A-SWITCH.json"
        self.finish(self.start_worker("before", card), 21)
        self.assertEqual(self.records(), {})
        self.assertFalse(saved.exists())
        self.cli("atlas.py", "build", "--wait", "0")
        self.assertFalse(self.pending.exists())
        self.assertFalse(saved.exists())
        self.assertEqual(self.records(), {})

        self.finish(self.start_worker("after", card), 22)
        self.assertEqual(self.records(), {"A-SWITCH": "switch"})
        self.assertTrue(self.status()["publication_pending"])
        self.assertTrue(self.pending.exists())
        self.assertFalse(saved.exists())
        self.assertEqual(set(json.loads(self.pending.read_bytes())), {"id", "sha256"})
        (self.root / card).unlink()  # Recovery must use the published snapshot.
        pin = hashlib.sha256((self.root / "note.md").read_bytes()).hexdigest()
        (self.root / "note.md").write_text("Changed since publication\n", encoding="utf8")
        self.cli("atlas.py", "build", "--wait", "0")
        self.assertFalse(self.status()["publication_pending"])
        self.assertFalse(self.pending.exists())
        recovered = saved.read_bytes()
        record = json.loads(recovered)
        self.assertEqual(record["title"], "switch")
        evidence = record["main_claims"][0]["evidence"][0]
        self.assertEqual(evidence["sha"], pin)
        self.assertNotIn("anchor_state", evidence)
        trace = json.loads(self.cli("atlas.py", "trace", "A-SWITCH"))
        self.assertEqual(trace["main_claims"][0]["evidence"][0]["anchor_state"], "stale")
        self.cli("atlas.py", "build", "--wait", "0")
        self.assertEqual(self.records(), {"A-SWITCH": "switch"})
        self.assertEqual(saved.read_bytes(), recovered)
