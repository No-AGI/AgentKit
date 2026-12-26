import argparse
import json
import sys

from . import __version__
from .adapters import render
from .audit import record
from .core import decode, validate
from .doctor import diagnose, inspect_rules
from .installer import change
from .language import ask, localize, translator
from .permissions import permits
from .profiles import combine, restrict
from .rules import ADAPTERS, RULES
from .secrets import status


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, self.tr("Invalid command. Use --help.") + "\n")


def load(filename):
    if filename == "-":
        return decode(sys.stdin.buffer.read(65537))
    with open(filename, "rb") as stream:
        return decode(stream.read(65537))


def layers(parser):
    for name in ("user", "machine", "project"):
        parser.add_argument("--" + name + "-profile")


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    tr = translator(argv)
    Parser.tr = staticmethod(tr)
    parser = Parser(
        prog="agentkit",
        description=tr("Check task cards and render instructions offline."),
    )
    parser.add_argument(
        "--lang", choices=["en", "ru"], default="en", help="English / Русский"
    )
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="action", required=True)
    doctor = sub.add_parser("doctor", help="discover local tools without starting them")
    doctor.add_argument("--project", help="inspect existing rule files")
    wizard = sub.add_parser("init", help="guided project setup")
    wizard.add_argument("project", nargs="?")
    wizard.add_argument("--adapter", choices=ADAPTERS)
    layers(wizard)
    descriptions = {
        "install": "install project rules",
        "update": "update managed rules",
        "rollback": "reverse the last change",
        "profile": "combine profile layers",
        "validate": "validate a task card",
        "render": "render instructions",
        "permit": "check a proposed write",
        "audit": "print a decision record",
    }
    for action in ("install", "update", "rollback", "profile"):
        cmd = sub.add_parser(action, help=descriptions[action])
        layers(cmd)
        if action != "profile":
            cmd.add_argument("project")
            cmd.add_argument("--adapter", choices=ADAPTERS)
            apply_mode = cmd.add_mutually_exclusive_group()
            apply_mode.add_argument(
                "--apply", action="store_true", help="apply the change"
            )
            apply_mode.add_argument(
                "--interactive", action="store_true", help="ask before applying"
            )
    sub.add_parser("rules", help="print the base rules")
    for action in ("validate", "render", "permit", "audit"):
        cmd = sub.add_parser(action, help=descriptions[action])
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
    localize(parser, tr)
    args = parser.parse_args(argv)
    try:
        profile = combine(
            [
                getattr(args, n + "_profile", None)
                for n in ("user", "machine", "project")
            ]
        )
        if args.action == "init":
            if not sys.stdin.isatty():
                raise ValueError()
            print(tr("Preview only unless confirmed."), file=sys.stderr)
            if not args.project:
                args.project = ask(tr("Project directory: "))
            if not args.project:
                raise ValueError()
            info = inspect_rules(args.project)
            print(
                json.dumps({"commands": diagnose()["commands"], **info}),
                file=sys.stderr,
            )
            print(tr("Only absent targets can be installed."), file=sys.stderr)
            args.action = "install"
            args.interactive = True
            args.apply = False
        if args.action == "doctor":
            report = diagnose()
            if args.project:
                report["rules"] = inspect_rules(args.project)
            output = json.dumps(report)
        elif args.action == "profile":
            output = json.dumps(profile)
        elif args.action in ("install", "update", "rollback"):
            adapter = args.adapter or profile["adapter"]
            if args.interactive:
                if not sys.stdin.isatty():
                    raise ValueError()
                if not args.adapter:
                    print(tr("Available: ") + ", ".join(ADAPTERS), file=sys.stderr)
                    adapter = ask(tr("Adapter") + " [" + adapter + "] ") or adapter
                preview = change(args.project, adapter, profile, args.action)
                print(json.dumps(preview), file=sys.stderr)
                if ask(tr("Type APPLY to continue: ")) != "APPLY":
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
    except (
        KeyboardInterrupt,
        EOFError,
        ValueError,
        TypeError,
        OSError,
        RecursionError,
    ):
        print('{"status":"invalid"}', file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
