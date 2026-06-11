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


def format_picker_lines(aliases: list[Alias]) -> list[str]:
    return [f"{a.label}\t{a.hme}" for a in aliases]


def parse_picker_selection(line: str, aliases: list[Alias]) -> Alias | None:
    line = line.strip()
    if not line:
        return None
    address = line.rsplit("\t", 1)[-1]
    for alias in aliases:
        if alias.hme == address:
            return alias
    return None


def format_table(aliases: list[Alias]) -> str:
    if not aliases:
        return "(no aliases)"
    width = max(len(a.label) for a in aliases)
    rows = [f"{a.label:<{width}}  {a.hme}" for a in aliases]
    return "\n".join(rows)


def _fzf_available() -> bool:
    return shutil.which("fzf") is not None


def run_fzf(lines: list[str]) -> str | None:
    proc = subprocess.run(
        ["fzf", "--with-nth=1", "--delimiter=\t", "--prompt=alias> "],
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
