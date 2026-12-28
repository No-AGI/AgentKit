import json
import stat
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from agentkit_portable.core import validate
from agentkit_portable.doctor import diagnose
from agentkit_portable.installer import change
from agentkit_portable.permissions import permits
from agentkit_portable.profiles import combine, restrict

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class ProfileTests(unittest.TestCase):
    def test_precedence_and_union(self):
        p = combine(
            [EXAMPLES / n for n in ("user.json", "machine.json", "project.json")]
        )
        self.assertEqual(
            p, {"adapter": "codex", "exclude": ["docs/drafts", "local-data", "private"]}
        )
        card = validate(restrict(json.loads((EXAMPLES / "edit.json").read_text()), p))
        self.assertFalse(permits(card, "docs/drafts/a"))
        self.assertFalse(permits(card, "docs/private/a"))
        self.assertTrue(permits(card, "docs/guide"))

    def test_no_privilege_fields(self):
        with self.assertRaises(ValueError):
            combine([EXAMPLES / "edit.json"])

    def test_no_exec(self):
        with (
            patch("shutil.which", return_value="/fake/cli"),
            patch("subprocess.Popen", side_effect=AssertionError),
        ):
            info = diagnose()
            self.assertIn("codex", info["commands"])
            self.assertNotIn("/fake", json.dumps(info))


class InstallerTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name).resolve()
        self.root = self.directory / "demo"
        self.root.mkdir()
        self.store = self.directory / "state"
        self.target = self.root / "AGENTS.md"

    def run_change(self, action, apply=True, exclude=None, adapter="generic"):
        return change(
            self.root,
            adapter,
            {"exclude": exclude or []},
            action,
            apply,
            storage=self.store,
        )

    def test_preview(self):
        self.assertFalse(self.run_change("install", False)["applied"])
        self.assertFalse(self.store.exists())
        self.assertFalse(self.target.exists())

    def test_install_update_rollback(self):
        self.run_change("install")
        old = self.target.read_bytes()
        self.assertFalse(self.run_change("update")["changed"])
        self.run_change("update", exclude=["archives"])
        self.assertIn(b"archives", self.target.read_bytes())
        self.run_change("rollback")
        self.assertEqual(old, self.target.read_bytes())
        events = next(self.store.glob("*/events.jsonl")).read_text().splitlines()
        self.assertEqual(len(events), 6)

    def test_quarantine(self):
        self.run_change("install")
        before = self.target.read_bytes()
        r = self.run_change("rollback")
        self.assertFalse(self.target.exists())
        self.assertEqual((self.root / r["quarantine"]).read_bytes(), before)
        self.run_change("rollback")
        self.assertEqual(self.target.read_bytes(), before)

    def test_foreign_file(self):
        self.target.write_bytes(b"existing")
        for a in ["install", "update", "rollback"]:
            with self.assertRaises(ValueError):
                self.run_change(a)
        self.assertEqual(self.target.read_bytes(), b"existing")

    def test_manual_edit(self):
        self.run_change("install")
        self.target.write_bytes(b"manual")
        for a in ["update", "rollback"]:
            with self.assertRaises(ValueError):
                self.run_change(a)
        self.assertEqual(self.target.read_bytes(), b"manual")

    def test_corrupt_backup(self):
        self.run_change("install")
        self.run_change("update", exclude=["docs"])
        events = next(self.store.glob("*/events.jsonl"))
        saved = json.loads(events.read_text().splitlines()[-1])["before"]
        (events.parent / saved).write_bytes(b"changed")
        with self.assertRaises(ValueError):
            self.run_change("rollback")

    def test_cursor(self):
        self.run_change("install", adapter="cursor")
        self.assertTrue(
            (self.root / ".cursor/rules/agentkit.mdc").read_text().startswith("---")
        )

    def test_link(self):
        link = self.root / ".cursor"
        target = self.directory / "junction-target"
        target.mkdir()
        try:
            link.symlink_to(target, target_is_directory=True)
        except OSError as error:
            if sys.platform != "win32" or getattr(error, "winerror", None) != 1314:
                raise
            import _winapi

            _winapi.CreateJunction(str(target), str(link))
            self.assertEqual(
                link.lstat().st_reparse_tag, stat.IO_REPARSE_TAG_MOUNT_POINT
            )
        with self.assertRaises(ValueError):
            self.run_change("install", adapter="cursor")
        self.assertEqual(list(target.iterdir()), [])
