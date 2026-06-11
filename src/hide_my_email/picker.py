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
