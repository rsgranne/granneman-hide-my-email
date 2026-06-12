import argparse
import re
import sys

from hide_my_email.auth import AuthError
from hide_my_email.client import HmeApiError
from hide_my_email.commands import (
    cmd_list,
    cmd_new,
    cmd_open,
    cmd_rm,
    default_deps,
)
from hide_my_email.config import ConfigError, load_config

_COMMANDS = {
    "new": cmd_new,
    "list": cmd_list,
    "ls": cmd_list,  # ls is an alias for list
    "rm": cmd_rm,
    "open": cmd_open,
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="hme", description="Manage iCloud+ Hide My Email aliases."
    )
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("new", help="Create a new alias and copy it to the clipboard")
    sub.add_parser(
        "list", aliases=["ls"],
        help="List aliases (fzf picker) and copy a selection",
    )
    sub.add_parser("rm", help="Deactivate-and-delete an alias to reclaim a slot")
    sub.add_parser("open", help="Open iCloud settings (break-glass fallback)")

    # argparse renders aliases as "list (ls)"; show the more common "list, ls".
    for choice in sub._choices_actions:
        if choice.metavar:
            choice.metavar = re.sub(r" \(([^)]+)\)$", r", \1", choice.metavar)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help(sys.stderr)
        return 2

    deps = default_deps()

    # `open` is the fallback: it must work without a valid config or auth.
    if args.command == "open":
        cmd_open(None, deps)
        return 0

    handler = _COMMANDS[args.command]

    try:
        config = load_config()
    except ConfigError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    try:
        handler(config, deps)
    except AuthError as exc:
        print(f"Authentication problem: {exc}", file=sys.stderr)
        return 1
    except HmeApiError as exc:
        print(
            f"iCloud returned an error: {exc}\n"
            "If this persists, run `hme open` to create one manually.",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
