import argparse
import json
import sys

from . import __version__
from .adapters import render
from .audit import record
from .core import decode, validate
from .permissions import permits
from .rules import ADAPTERS, RULES
from .secrets import status


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "Invalid command. Use --help.\n")


def load(filename):
    if filename == "-":
        return decode(sys.stdin.buffer.read(65537))
    with open(filename, "rb") as stream:
        return decode(stream.read(65537))


def main(argv=None):
    parser = Parser(
        prog="agentkit-portable",
        description="Check task cards and render instructions offline.",
    )
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("rules", help="print the base rules")
    for action in ("validate", "render", "permit", "audit"):
        cmd = sub.add_parser(action)
        cmd.add_argument("card", help="task JSON file or - for stdin")
        if action == "render":
            cmd.add_argument("--adapter", choices=ADAPTERS, default="generic")
        if action == "permit":
            cmd.add_argument("path", help="relative path for a proposed write")
    for action in ("plan", "check"):
        cmd = sub.add_parser(
            action,
            help="secret permission"
            if action == "plan"
            else "native secret availability",
        )
        for field in ("policy", "project", "role", "label"):
            cmd.add_argument(field)
    args = parser.parse_args(argv)
    try:
        if args.action == "rules":
            output = RULES
        elif args.action in ("plan", "check"):
            result = status(
                load(args.policy),
                args.project,
                args.role,
                args.label,
                probe=args.action == "check",
            )
            print(json.dumps({"status": result}))
            return {
                "allowed": 0,
                "ready": 0,
                "missing": 3,
                "denied": 4,
                "unavailable": 5,
            }[result]
        else:
            card = validate(load(args.card))
            if args.action == "permit":
                ok = permits(card, args.path)
                print(json.dumps({"permitted": ok}))
                return 0 if ok else 4
            if args.action == "render":
                output = render(card, args.adapter)
            elif args.action == "audit":
                output = json.dumps(record(card, "validated"))
            else:
                output = json.dumps({"valid": True, "write": card["write"]})
        sys.stdout.buffer.write((output.rstrip() + "\n").encode())
        return 0
    except (ValueError, TypeError, OSError, RecursionError):
        print('{"status":"invalid"}', file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
