"""Render text only, never modify an editor or spawn a client."""

import json

from .core import validate
from .rules import ADAPTERS, RULES


def render(card, adapter="generic"):
    validate(card)
    if adapter not in ADAPTERS:
        raise ValueError()
    text = (
        RULES
        + "\n## Task card\n\n"
        + json.dumps(card, ensure_ascii=False, indent=2)
        + "\n"
    )
    if adapter == "cursor":
        return "---\ndescription: Scoped task card\nalwaysApply: false\n---\n" + text
    return text
