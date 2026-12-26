import json

from .permissions import parts, permits

FIELDS = {
    "task",
    "goal",
    "root",
    "write",
    "allow",
    "exclude",
    "owner",
    "journal",
    "checks",
    "rollback",
}


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError()
        result[key] = value
    return result


def decode(raw):
    if len(raw) > 65536:
        raise ValueError()
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)


def validate(card):
    if type(card) is not dict or set(card) != FIELDS or type(card["write"]) is not bool:
        raise ValueError()
    for field in ("task", "goal", "owner", "rollback", "journal", "root"):
        value = card[field]
        if not isinstance(value, str) or not value.isprintable():
            raise ValueError()
        if (card["write"] or field in ("task", "goal")) and not value.strip():
            raise ValueError()
    for field in ("allow", "exclude", "checks"):
        if not isinstance(card[field], list) or not all(
            isinstance(x, str) and x.strip() and x.isprintable() for x in card[field]
        ):
            raise ValueError()
    if card["root"]:
        parts(card["root"], root=True)
    for path in card["exclude"]:
        parts(path)
    if card["write"]:
        if not card["allow"] or not card["checks"]:
            raise ValueError()
        for path in [*card["allow"], card["journal"]]:
            if not permits(card, path):
                raise ValueError()
    elif card["allow"] or card["journal"]:
        raise ValueError()
    return card
