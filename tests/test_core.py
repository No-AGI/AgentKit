import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

from agentkit_portable.adapters import render
from agentkit_portable.audit import record
from agentkit_portable.core import decode, validate
from agentkit_portable.permissions import parts, permits
from agentkit_portable.rules import ADAPTERS
from agentkit_portable.secrets import status

ROOT = Path(__file__).resolve().parents[1]


def fixture(name):
    return decode((ROOT / "examples" / (name + ".json")).read_bytes())


class CardTests(unittest.TestCase):
    def test_examples(self):
        for name in ("review", "edit"):
            self.assertEqual(validate(fixture(name)), fixture(name))

    def test_windows_root(self):
        self.assertTrue(validate(dict(fixture("edit"), root=r"D:\work\demo")))

    def test_reject_ambiguous_json(self):
        with self.assertRaises(ValueError):
            decode(b'{"write":false,"write":true}')
        with self.assertRaises(ValueError):
            decode(b" " * 65537)

    def test_unknown_fields(self):
        with self.assertRaises(ValueError):
            validate(dict(fixture("review"), token="example"))

    def test_write_guard(self):
        for k, v in [
            ("root", "/"),
            ("root", "C:/"),
            ("root", "//server/share"),
            ("write", 1),
            ("owner", ""),
            ("allow", []),
            ("checks", []),
            ("journal", "other/log"),
            ("journal", "docs/private/log"),
            ("rollback", ""),
        ]:
            with self.subTest(field=k), self.assertRaises(ValueError):
                validate(dict(fixture("edit"), **{k: v}))

    def test_no_readonly_writes(self):
        self.assertFalse(permits(fixture("review"), "docs/readme.md"))
        with self.assertRaises(ValueError):
            validate(dict(fixture("review"), allow=["docs"]))

    def test_scope(self):
        for path in [
            "docs/guide.md",
            r"docs\guide.md",
            "docs/privateer",
            "docs/说明.md",
        ]:
            self.assertTrue(permits(fixture("edit"), path))
        for path in ["other", "docs2/a", "DOCS/a", "docs/Private/a", "docs/private"]:
            self.assertFalse(permits(fixture("edit"), path))

    def test_unsafe_paths(self):
        for path in [
            "../x",
            "docs//a",
            "docs/..",
            "docs/./a",
            "docs/a.",
            "docs/a ",
            "docs/.git/index",
            "docs/nul.txt",
            "docs/COM1",
            "docs/a:b",
            "docs/*",
            "docs/a\nb",
            "docs/cafe\u0301",
            "C:/foo",
            "/tmp/x",
            r"\\host\folder",
        ]:
            with self.subTest(path=path), self.assertRaises(ValueError):
                parts(path)

    def test_render(self):
        for adapter in ADAPTERS:
            text = render(fixture("review"), adapter)
            self.assertIn("review-docs", text)
            self.assertIn("read-only", text)
            self.assertEqual(text.startswith("---"), adapter == "cursor")

    def test_audit_minimizes_content(self):
        card = fixture("edit")
        entry = record(card, "validated")
        self.assertNotIn(card["goal"], json.dumps(entry))
        self.assertEqual(
            entry["card_sha256"],
            record(dict(reversed(list(card.items()))), "validated")["card_sha256"],
        )


class SecretTests(unittest.TestCase):
    def test_deny_before_lookup(self):
        for project, role in [("demo", "reviewer"), ("unknown", "operator")]:
            factory = Mock()
            self.assertEqual(
                status(
                    fixture("policy"),
                    project,
                    role,
                    "service",
                    probe=True,
                    factory=factory,
                ),
                "denied",
            )
            factory.assert_not_called()

    def test_plan_never_reads(self):
        factory = Mock()
        self.assertEqual(
            status(fixture("policy"), "demo", "operator", "service", factory=factory),
            "allowed",
        )
        factory.assert_not_called()

    def test_no_value_or_error_output(self):
        factory = Mock()
        factory.return_value.get_password.side_effect = [
            "dummy",
            None,
            RuntimeError("sensitive"),
        ]
        for expected in ["ready", "missing", "unavailable"]:
            self.assertEqual(
                status(
                    fixture("policy"),
                    "demo",
                    "operator",
                    "service",
                    probe=True,
                    factory=factory,
                ),
                expected,
            )

    def test_invalid_policy(self):
        with self.assertRaises(ValueError):
            status(
                {"version": 1, "projects": {"demo": {"operator": ["*"]}}},
                "demo",
                "operator",
                "anything",
            )


class CliTests(unittest.TestCase):
    def run_cli(self, args, data=b""):
        return subprocess.run(
            [sys.executable, "-B", "-m", "agentkit_portable", *args],
            cwd=ROOT,
            capture_output=True,
            input=data,
            check=False,
        )

    def test_stdin(self):
        result = self.run_cli(["validate", "-"], json.dumps(fixture("review")).encode())
        self.assertEqual(result.returncode, 0)
        self.assertFalse(json.loads(result.stdout)["write"])

    def test_no_echo(self):
        for args in [["validate", "-"], ["nonsense", "private-sentinel"]]:
            p = self.run_cli(args, b"private-sentinel")
            self.assertEqual(p.returncode, 2)
            self.assertNotIn(b"private-sentinel", p.stderr + p.stdout)

    def test_denied(self):
        self.assertEqual(
            self.run_cli(
                ["permit", "examples/edit.json", "docs/private/data"]
            ).returncode,
            4,
        )
