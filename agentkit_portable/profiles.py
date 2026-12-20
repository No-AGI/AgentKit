"""Explicit, additive policy layers. Never auto-load files from a checkout."""

from .core import decode
from .permissions import parts
from .rules import ADAPTERS


def combine(paths):
    adapter = "generic"
    excluded = set()
    for path in paths:
        if path is None:
            continue
        with open(path, "rb") as stream:
            obj = decode(stream.read(65537))
        if not isinstance(obj, dict) or set(obj) - {"adapter", "exclude"}:
            raise ValueError()
        adapter = obj.get("adapter", adapter)
        values = obj.get("exclude", [])
        if adapter not in ADAPTERS or not isinstance(values, list):
            raise ValueError()
        for value in values:
            excluded.add("/".join(parts(value)))
    return {"adapter": adapter, "exclude": sorted(excluded)}


def restrict(card, profile):
    return {**card, "exclude": sorted(set(card["exclude"]) | set(profile["exclude"]))}
