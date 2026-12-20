"""Status-only adapter. No plaintext fallback, value output or client injection."""

import re
import sys

LABEL = re.compile(r"[a-z][a-z0-9-]{1,48}")


def backend():
    if sys.platform == "win32":
        from keyring.backends.Windows import WinVaultKeyring as Store
    elif sys.platform == "darwin":
        from keyring.backends.macOS import Keyring as Store
    elif sys.platform == "linux":
        from keyring.backends.SecretService import Keyring as Store
    else:
        raise RuntimeError()
    return Store()


def status(policy, project, role, label, *, probe=False, factory=None):
    if type(policy) is not dict or set(policy) != {"version", "projects"}:
        raise ValueError()
    if type(policy["version"]) is not int or policy["version"] != 1:
        raise ValueError()
    projects = policy["projects"]
    if not isinstance(projects, dict):
        raise TypeError()
    for name, grants in projects.items():
        if not LABEL.fullmatch(name) or not isinstance(grants, dict):
            raise ValueError()
        for agent, labels in grants.items():
            if not LABEL.fullmatch(agent) or not isinstance(labels, list):
                raise ValueError()
            if not all(isinstance(s, str) and LABEL.fullmatch(s) for s in labels):
                raise ValueError()
    if label not in projects.get(project, {}).get(role, []):
        return "denied"
    if not probe:
        return "allowed"
    try:
        provider = (factory or backend)()
        return (
            "ready"
            if provider.get_password("agentkit." + project, label)
            else "missing"
        )
    except Exception:  # noqa: BLE001 - never emit keyring errors
        return "unavailable"
