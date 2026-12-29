"""End-to-end checks in a temporary directory. No user data or accounts."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class PublicInstallation(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        source = Path(__file__).resolve().parent
        for path in [*source.glob("*.py"), source / "index.tpl"]:
            shutil.copyfile(path, self.root / path.name)
        for name in ("data", "examples"):
            shutil.copytree(source / name, self.root / name)

    def run_cli(self, *args, ok=True):
        result = subprocess.run([sys.executable, "-B", "-X", "utf8", *args], cwd=self.root,
                                capture_output=True, encoding="utf8", timeout=30)
        self.assertEqual(result.returncode == 0, ok, result.stderr)
        return result.stdout

    def test_first_run(self):
        self.assertEqual(json.loads(self.run_cli("atlas.py", "build"))["math"]["studies"], 0)
        self.run_cli("demo.py")
        self.run_cli("demo.py")
        self.assertIn("A-DEMO", (self.root / "vault/index.html").read_text(encoding="utf8"))
        data = json.loads(self.run_cli("atlas.py", "prep", "A-DEMO", "--compact"))
        self.assertEqual(len(data["studies"]), 1)
        self.assertEqual(data["cases"][0]["id"], "CE-SUCCESSOR")
        self.assertEqual(data["chats"], [])
        self.assertIn("finite A", data["_external"]["proofpaths"][0]["missing"])

    def test_registration_and_snapshot(self):
        self.run_cli("demo.py")
        folder = self.root / "private"
        folder.mkdir()
        card = json.loads((self.root / "examples/card.json").read_bytes())
        card.update(id="A-NEW", parents=["A-DEMO"], sources=["note.md"], examples=[])
        (folder / "card.json").write_text(json.dumps(card), encoding="utf8")
        source = folder / "note.md"
        source.write_text("本地检索测试 </script>", encoding="utf8")
        self.run_cli("register.py", "private/card.json", "--check")
        self.run_cli("atlas.py", "detail", "A-NEW", ok=False)
        self.run_cli("register.py", "private/card.json")
        self.run_cli("register.py", "private/card.json", ok=False)
        self.assertIn("A-DEMO", self.run_cli("atlas.py", "graph", "A-NEW"))
        source.rename(folder / "moved.md")
        self.run_cli("atlas.py", "build", ok=False)
        self.assertIn("本地检索测试", self.run_cli("atlas.py", "docs", "本地检索测试"))

    def test_privacy_default(self):
        self.run_cli("atlas.py", "build")
        self.run_cli("atlas.py", "sync", ok=False)
        self.assertEqual(json.loads(self.run_cli("atlas.py", "status"))["dialogs"]["messages"], 0)
