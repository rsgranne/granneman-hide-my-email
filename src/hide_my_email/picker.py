import shutil
import subprocess
from dataclasses import dataclass


@dataclass
class Alias:
    hme: str           # the actual address
    label: str
    note: str
    anonymous_id: str  # id used by deactivate/delete
    is_active: bool


def _aligned_rows(aliases: list[Alias]) -> list[str]:
    """Label-padded rows so the address column lines up: "label  address"."""
    width = max((len(a.label) for a in aliases), default=0)
    return [f"{a.label:<{width}}  {a.hme}" for a in aliases]


def format_picker_lines(aliases: list[Alias]) -> list[str]:
    # Show the address alongside the label so aliases that share a label
    # (e.g. two "pensies.com") can be told apart in the picker.
    return _aligned_rows(aliases)


def parse_picker_selection(line: str, aliases: list[Alias]) -> Alias | None:
    line = line.strip()
    if not line:
        return None
    # The address is always the last whitespace-separated token (addresses
    # never contain spaces; labels may), so this is robust to spaced labels.
    address = line.split()[-1]
    for alias in aliases:
        if alias.hme == address:
            return alias
    return None


def format_table(aliases: list[Alias]) -> str:
    if not aliases:
        return "(no aliases)"
    return "\n".join(_aligned_rows(aliases))


def _fzf_available() -> bool:
    return shutil.which("fzf") is not None


def run_fzf(lines: list[str]) -> str | None:
    proc = subprocess.run(
        ["fzf", "--prompt=alias> "],
        input="\n".join(lines),
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:  # 130 = user pressed Esc / Ctrl-C
        return None
    return proc.stdout.strip() or None


def pick_alias(aliases: list[Alias]) -> Alias | None:
    if not aliases:
        return None
    if not _fzf_available():
        print(format_table(aliases))
        return None
    selection = run_fzf(format_picker_lines(aliases))
    if selection is None:
        return None
    return parse_picker_selection(selection, aliases)
