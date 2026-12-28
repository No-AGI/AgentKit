"""Run the offline AgentKit walkthrough in disposable directories.

From the repository root: ``python -B examples/demo.py``.
Only the Python standard library is used.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def invoke(args: list[str], env: dict[str, str], *, expected: int = 0) -> str:
    result = subprocess.run(
        [sys.executable, "-B", "-m", "agentkit_portable", *args],
        cwd=ROOT,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode != expected:
        raise RuntimeError(
            f"CLI {' '.join(args)} returned {result.returncode}, expected {expected}: "
            f"{result.stderr.strip()}"
        )
    return result.stdout.strip()


def main() -> None:
    if not __debug__:
        raise RuntimeError("Run this demo without python -O; its checks use assertions.")
    originals = {p.relative_to(ROOT).as_posix(): sha(p) for p in (ROOT / "examples").glob("*.json")}
    with tempfile.TemporaryDirectory(prefix="agentkit-demo-") as temp:
        base = Path(temp)
        home, project = base / "home", base / "project"
        home.mkdir()
        project.mkdir()
        sample = project / "user-notes.txt"
        sample.write_text("disposable project fixture\n", encoding="utf-8")
        project_originals = {sample.name: sha(sample)}
        env = os.environ.copy()
        env["PYTHONPATH"] = str(ROOT) + os.pathsep + env.get("PYTHONPATH", "")
        env["HOME"] = str(home)
        env["USERPROFILE"] = str(home)

        card_path = ROOT / "examples" / "edit.json"

        print("1. Render the same card with every adapter")
        lengths = {}
        for adapter in ("generic", "codex", "claude", "gemini", "cursor", "opencode"):
            rendered = invoke(["render", str(card_path), "--adapter", adapter], env)
            assert "Correct the setup guide." in rendered
            lengths[adapter] = len(rendered)
        print("   rendered character counts:", json.dumps(lengths, sort_keys=True))

        print("2. Permit allowed, excluded, and outside paths")
        checks = {}
        for path, code in (("docs/guide.md", 0), ("docs/private/notes.md", 4), ("src/main.py", 4)):
            output = invoke(["permit", str(card_path), path], env, expected=code)
            checks[path] = json.loads(output)["permitted"]
        assert checks == {
            "docs/guide.md": True,
            "docs/private/notes.md": False,
            "src/main.py": False,
        }
        print("   decisions:", json.dumps(checks, sort_keys=True))

        print("3. Preview, apply, and verify a no-op update")
        adapter = "cursor"
        target = project / ".cursor" / "rules" / "agentkit.mdc"
        preview = json.loads(invoke(["install", str(project), "--adapter", adapter], env))
        assert not target.exists(), "preview unexpectedly created the target"
        applied = json.loads(
            invoke(["install", str(project), "--adapter", adapter, "--apply"], env)
        )
        managed_bytes = target.read_bytes()
        repeat = json.loads(invoke(["update", str(project), "--adapter", adapter, "--apply"], env))
        assert preview["changed"] and not preview["applied"]
        assert applied["applied"] and not repeat["changed"] and not repeat["applied"]
        assert target.read_bytes() == managed_bytes
        print("   preview/apply/repeat:", json.dumps([preview, applied, repeat], sort_keys=True))

        print("4. Reject tampering, then rollback and safely reinstall")
        tampered_bytes = target.read_bytes() + b"\nlocal tampering\n"
        target.write_bytes(tampered_bytes)
        rejected = invoke(
            ["rollback", str(project), "--adapter", adapter, "--apply"], env, expected=2
        )
        assert not rejected
        assert target.read_bytes() == tampered_bytes, "rejected rollback changed the tampered file"
        target.write_bytes(managed_bytes)
        rollback = json.loads(
            invoke(["rollback", str(project), "--adapter", adapter, "--apply"], env)
        )
        reinstall = json.loads(
            invoke(["install", str(project), "--adapter", adapter, "--apply"], env)
        )
        assert rollback["applied"] and reinstall["applied"]
        assert target.read_bytes() == managed_bytes
        print(
            "   tampered target rejected; restored managed bytes, rolled back and reinstalled byte-for-byte"
        )

        print("5. Diagnose parallel rules and an unresolved import")
        unresolved = base / "unresolved-import"
        unresolved.mkdir()
        (unresolved / "GEMINI.md").write_text("@AGENTS.md\n", encoding="utf-8")
        unresolved_report = json.loads(invoke(["doctor", "--project", str(unresolved)], env))
        unresolved_warnings = unresolved_report["rules"]["warnings"]
        assert "unresolved-import:GEMINI.md" in unresolved_warnings
        parallel = base / "parallel-rules"
        parallel.mkdir()
        (parallel / "AGENTS.md").write_text("# Project rules\n", encoding="utf-8")
        (parallel / "CLAUDE.md").write_text("# Separate Claude rules\n", encoding="utf-8")
        report = json.loads(invoke(["doctor", "--project", str(parallel)], env))
        parallel_warnings = report["rules"]["warnings"]
        assert "parallel-rules:CLAUDE.md" in parallel_warnings
        print("   unresolved import:", json.dumps(unresolved_warnings, sort_keys=True))
        print("   parallel rules:", json.dumps(parallel_warnings, sort_keys=True))
        print("   local tool names found:", len(report["commands"]))

        current = {
            p.relative_to(ROOT).as_posix(): sha(p) for p in (ROOT / "examples").glob("*.json")
        }
        assert current == originals, "example input files changed during demo"
        print("   verified: checkout example JSON hashes unchanged")
        assert {p.name: sha(p) for p in project.iterdir() if p.is_file()} == project_originals
        print("   verified: disposable project fixture hash unchanged")
    print("Demo complete; temporary project and private history were removed.")


if __name__ == "__main__":
    main()
