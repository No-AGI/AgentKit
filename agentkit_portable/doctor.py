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
    return dict(
        system=sys.platform,
        python=platform.python_version(),
        commands=commands,
        desktop=desktop,
        keyring_installed=importlib.util.find_spec("keyring") is not None,
    )
