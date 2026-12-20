import argparse
import json
import sys

from . import __version__
from .adapters import render
from .audit import record
from .core import decode, validate
from .doctor import diagnose
from .installer import change
from .permissions import permits
from .profiles import combine, restrict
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


def layers(parser):
    for name in ("user", "machine", "project"):
        parser.add_argument("--" + name + "-profile")


def main(argv=None):
    parser = Parser(
        prog="agentkit",
        description="Check task cards and render instructions offline.",
    )
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("doctor", help="discover local tools without starting them")
    for action in ("install", "update", "rollback", "profile"):
        cmd = sub.add_parser(action)
        layers(cmd)
        if action != "profile":
            cmd.add_argument("project")
            cmd.add_argument("--adapter", choices=ADAPTERS)
            apply_mode = cmd.add_mutually_exclusive_group()
            apply_mode.add_argument("--apply", action="store_true")
            apply_mode.add_argument("--interactive", action="store_true")
    sub.add_parser("rules", help="print the base rules")
    for action in ("validate", "render", "permit", "audit"):
        cmd = sub.add_parser(action)
        layers(cmd)
        cmd.add_argument("card", help="task JSON file or - for stdin")
        if action == "render":
            cmd.add_argument("--adapter", choices=ADAPTERS)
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
        profile = combine(
            [
                getattr(args, n + "_profile", None)
                for n in ("user", "machine", "project")
            ]
        )
        if args.action == "doctor":
            output = json.dumps(diagnose())
        elif args.action == "profile":
            output = json.dumps(profile)
        elif args.action in ("install", "update", "rollback"):
            adapter = args.adapter or profile["adapter"]
            if args.interactive:
                if not sys.stdin.isatty():
                    raise ValueError()
                if not args.adapter:
                    print("Available: " + ", ".join(ADAPTERS), file=sys.stderr)
                    adapter = input("Adapter [" + adapter + "] ").strip() or adapter
                preview = change(args.project, adapter, profile, args.action)
                print(json.dumps(preview), file=sys.stderr)
                if input("Type APPLY to continue: ") != "APPLY":
                    return 4
                args.apply = True
            output = json.dumps(
                change(args.project, adapter, profile, args.action, args.apply)
            )
        elif args.action == "rules":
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
            card = validate(restrict(validate(load(args.card)), profile))
            if args.action == "permit":
                ok = permits(card, args.path)
                print(json.dumps({"permitted": ok}))
                return 0 if ok else 4
            if args.action == "render":
                output = render(card, args.adapter or profile["adapter"])
            elif args.action == "audit":
                output = json.dumps(record(card, "validated"))
            else:
                output = json.dumps({"valid": True, "write": card["write"]})
        sys.stdout.buffer.write((output.rstrip() + "\n").encode())
        return 0
    except (EOFError, ValueError, TypeError, OSError, RecursionError):
        print('{"status":"invalid"}', file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
