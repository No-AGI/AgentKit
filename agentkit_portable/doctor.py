"""Read-only discovery. Do not execute discovered tools or load user settings."""

import importlib.util
import platform
import shutil
import sys
from pathlib import Path


def diagnose():
    names = (
        "codex",
        "claude",
        "opencode",
        "gemini",
        "cursor",
        "code",
        "windsurf",
        "idea",
    )
    commands = [name for name in names if shutil.which(name)]
    desktop = []
    for label, paths in {
        "VS Code": ("AppData/Local/Programs/Microsoft VS Code/Code.exe",),
        "Cursor": ("AppData/Local/Programs/cursor/Cursor.exe",),
    }.items():
        if any((Path.home() / p).is_file() for p in paths):
            desktop.append(label)
    if sys.platform == "darwin":
        for name in ("Visual Studio Code", "Cursor", "Windsurf"):
            if (Path("/Applications") / (name + ".app")).is_dir():
                desktop.append(name)
    return {
        "system": sys.platform,
        "python": platform.python_version(),
        "commands": commands,
        "desktop": desktop,
        "keyring_installed": importlib.util.find_spec("keyring") is not None,
    }


def inspect_rules(project):
    """Check only known names. No recursive search or rule execution."""
    from .installer import TARGETS, change, guard

    root = Path(project).absolute()
    if not root.is_dir() or root == root.parent or ".." in root.parts:
        raise ValueError()
    guard(root)
    results = {}
    for name in sorted(set(TARGETS.values()) | {".cursorrules"}):
        p = root / name
        try:
            guard(p)
            if not p.exists():
                results[name] = "absent"
            elif not p.is_file() or p.stat().st_size > 1048576:
                results[name] = "blocked"
            elif (
                name in ("CLAUDE.md", "GEMINI.md")
                and p.read_bytes().strip() == b"@AGENTS.md"
            ):
                results[name] = "import"
            elif name == ".cursorrules":
                results[name] = "legacy"
            else:
                adapter = next(k for k, v in TARGETS.items() if v == name)
                try:
                    change(root, adapter, {"exclude": []}, "update")
                    results[name] = "managed"
                except (ValueError, OSError, KeyError, TypeError):
                    results[name] = "existing-or-edited"
        except (ValueError, OSError):
            results[name] = "blocked"
    warnings = []
    for name, state in results.items():
        if state == "blocked":
            warnings.append("blocked:" + name)
        if state == "import" and results["AGENTS.md"] in ("absent", "blocked"):
            warnings.append("unresolved-import:" + name)
        if (
            name in ("CLAUDE.md", "GEMINI.md")
            and state in ("existing-or-edited", "managed")
            and results["AGENTS.md"] != "absent"
        ):
            warnings.append("parallel-rules:" + name)
    if results[".cursorrules"] != "absent" and results[TARGETS["cursor"]] != "absent":
        warnings.append("parallel-rules:cursor")
    return {"files": results, "warnings": warnings}
