"""Lexical scope checks only. The host enforces real filesystem isolation."""

import re
import unicodedata


def parts(value, *, root=False):
    if not isinstance(value, str) or not value:
        raise ValueError()
    if not unicodedata.is_normalized("NFC", value) or not value.isprintable():
        raise ValueError()
    path = value.replace("\\", "/")
    if root:
        if value.startswith("\\") or not re.match(r"^(?:[A-Za-z]:)?/[^/]", path):
            raise ValueError()
        path = path.split("/", 1)[1]
    result = []
    for item in path.split("/"):
        if (
            not item
            or item != item.strip()
            or item.endswith(".")
            or re.search(r'[<>:"|?*\x00-\x1f\x7f]', item)
            or re.fullmatch(
                r"(?i)(?:con|prn|aux|nul|conin\$|conout\$|(?:com|lpt)[1-9¹²³])",
                item.split(".")[0].rstrip(),
            )
            or item.casefold() == ".git"
        ):
            raise ValueError()
        result.append(item)
    return tuple(result)


def inside(path, prefix):
    return path[: len(prefix)] == prefix


def permits(card, path):
    key = parts(path)
    return (
        card["write"]
        and any(inside(key, parts(x)) for x in card["allow"])
        and not any(
            inside(
                tuple(t.casefold() for t in key), tuple(t.casefold() for t in parts(x))
            )
            for x in card["exclude"]
        )
    )
