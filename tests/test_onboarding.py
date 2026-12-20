import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from agentkit_portable.__main__ import main
from agentkit_portable.doctor import inspect_rules


class OnboardingTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()

    def test_imports(self):
        (self.root / "CLAUDE.md").write_bytes(b"@AGENTS.md\n")
        self.assertIn(
            "unresolved-import:CLAUDE.md", inspect_rules(self.root)["warnings"]
        )
        (self.root / "AGENTS.md").write_bytes(b"custom")
        self.assertFalse(inspect_rules(self.root)["warnings"])

    def test_parallel(self):
        for name in (
            "CLAUDE.md",
            "AGENTS.md",
            ".cursorrules",
            ".cursor/rules/agentkit.mdc",
        ):
            target = self.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(b"do not print this")
        report = inspect_rules(self.root)
        self.assertNotIn("do not print this", str(report))
        self.assertIn("parallel-rules:CLAUDE.md", report["warnings"])
        self.assertIn("parallel-rules:cursor", report["warnings"])

    def test_local_help(self):
        out = io.StringIO()
        with redirect_stdout(out), self.assertRaises(SystemExit):
            main(["--lang", "ru", "--help"])
        self.assertIn("мастер настройки", out.getvalue())

    def test_cancel(self):
        with (
            patch("sys.stdin.isatty", return_value=True),
            patch("builtins.input", side_effect=["codex", "no"]),
            redirect_stderr(io.StringIO()),
        ):
            self.assertEqual(main(["init", str(self.root)]), 4)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_wizard(self):
        output = io.TextIOWrapper(io.BytesIO())
        with (
            patch("sys.stdin.isatty", return_value=True),
            patch("builtins.input", side_effect=[str(self.root), "codex", "APPLY"]),
            patch(
                "pathlib.Path.home", return_value=self.root.parent / "unused-test-home"
            ),
            patch(
                "agentkit_portable.__main__.change", return_value={"changed": True}
            ) as change,
            redirect_stderr(io.StringIO()),
            redirect_stdout(output),
        ):
            self.assertEqual(main(["--lang", "ru", "init"]), 0)
            self.assertEqual(change.call_count, 2)
            self.assertTrue(change.call_args.args[-1])

    def test_no_pipe(self):
        with (
            patch("sys.stdin.isatty", return_value=False),
            redirect_stderr(io.StringIO()),
        ):
            self.assertEqual(main(["init", str(self.root)]), 2)
