"""Minimal decision records. The caller chooses where to store them."""

import datetime
import hashlib
import json


def record(card, decision):
    encoded = json.dumps(
        card, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode()
    return {
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "card_sha256": hashlib.sha256(encoded).hexdigest(),
        "write_requested": card["write"],
        "decision": decision,
    }
