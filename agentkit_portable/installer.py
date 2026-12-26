"""Manage one complete, explicitly owned rules file per project and adapter."""

import hashlib
import json
import os
import stat
import uuid
from datetime import UTC, datetime
from pathlib import Path

from .rules import RULES

TARGETS = {
    "generic": "AGENTS.md",
    "codex": "AGENTS.md",
    "opencode": "AGENTS.md",
    "claude": "CLAUDE.md",
    "gemini": "GEMINI.md",
    "cursor": ".cursor/rules/agentkit.mdc",
}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def guard(path):
    for p in (path, *path.parents):
        try:
            s = p.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(s.st_mode) or getattr(s, "st_file_attributes", 0) & 1024:
            raise ValueError()
        if p == path and stat.S_ISREG(s.st_mode) and s.st_nlink != 1:
            raise ValueError()


def rules(adapter, profile):
    prefix = (
        "---\ndescription: AgentKit project rules\nalwaysApply: false\n---\n"
        if adapter == "cursor"
        else ""
    )
    text = prefix + "<!-- managed by AgentKit -->\n" + RULES
    if profile["exclude"]:
        text += (
            "\n## Excluded relative paths\n\n"
            + json.dumps(profile["exclude"], ensure_ascii=False)
            + "\n"
        )
    return text.encode()


def write_new(path, data):
    with path.open("xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())


def change(root, adapter, profile, action, apply=False, *, storage=None):
    if action not in ("install", "update", "rollback") or adapter not in TARGETS:
        raise ValueError()
    root = Path(root).absolute()
    if ".." in root.parts or not root.is_dir() or root == root.parent:
        raise ValueError()
    target = root / TARGETS[adapter]
    guard(target)
    home = storage if storage is not None else Path.home() / ".agentkit" / "history"
    store = home / digest(os.path.normcase(str(target)).encode())
    ledger = store / "events.jsonl"
    guard(ledger)
    if store.is_relative_to(root):
        raise ValueError()
    history = []
    if ledger.exists():
        history = [
            json.loads(line) for line in ledger.read_text(encoding="utf-8").splitlines()
        ]
        if not history or history[-1]["event"] != "done":
            raise ValueError()
    last = history[-1] if history else None
    if target.exists() and (not target.is_file() or target.stat().st_size > 1048576):
        raise ValueError()
    old = target.read_bytes() if target.exists() else None
    prev = digest(old) if old is not None else None
    if prev != (last["after"] if last else None):
        raise ValueError()
    if action == "install" and old is not None:
        raise ValueError()
    if action == "update" and old is None:
        raise ValueError()
    if action == "rollback":
        if not last:
            raise ValueError()
        saved = last["before"]
        new = None
        if saved is not None:
            if len(saved) != 64 or any(c not in "0123456789abcdef" for c in saved):
                raise ValueError()
            saved_path = store / saved
            guard(saved_path)
            new = saved_path.read_bytes()
            if digest(new) != saved:
                raise ValueError()
    else:
        new = rules(adapter, profile)
    after = digest(new) if new is not None else None
    result = {
        "action": action,
        "target": TARGETS[adapter],
        "changed": prev != after,
        "applied": False,
    }
    if not apply or prev == after:
        return result

    store.mkdir(mode=0o700, parents=True, exist_ok=True)
    guard(ledger)
    lock = store / "active.lock"
    with lock.open("xb") as f:
        f.write(str(os.getpid()).encode())
    token = uuid.uuid4().hex
    try:
        if old is not None:
            snapshot = store / prev
            guard(snapshot)
            if not snapshot.exists():
                write_new(snapshot, old)
            if snapshot.read_bytes() != old:
                raise ValueError()

        def log(event):
            row = {
                "time": datetime.now(UTC).isoformat(),
                "event": event,
                "id": token,
                "action": action,
                "before": prev,
                "after": after,
                "target": str(target),
            }
            with ledger.open("a", encoding="utf-8") as f:
                f.write(json.dumps(row) + "\n")
                f.flush()
                os.fsync(f.fileno())

        guard(target)
        if (target.read_bytes() if target.exists() else None) != old:
            raise ValueError()
        log("prepare")
        target.parent.mkdir(parents=True, exist_ok=True)
        if new is None:
            name = ".agentkit-quarantine-" + token + ".disabled"
            target.rename(target.with_name(name))
            result["quarantine"] = name
        elif old is None:
            write_new(target, new)
        else:
            pending = target.with_name(".agentkit-" + token + ".pending")
            write_new(pending, new)
            if target.read_bytes() != old:
                raise ValueError()
            os.replace(pending, target)
        if (target.read_bytes() if target.exists() else None) != new:
            raise ValueError()
        log("done")
        result["applied"] = True
        return result
    finally:
        lock.rename(store / (token + ".lock.closed"))
