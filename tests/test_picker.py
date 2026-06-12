from hide_my_email.picker import (
    Alias,
    format_picker_lines,
    format_table,
    parse_picker_selection,
)


def make_alias(hme, label, active=True):
    return Alias(
        hme=hme,
        label=label,
        note="",
        anonymous_id="id-" + hme,
        is_active=active,
    )


def test_picker_lines_show_label_and_address():
    aliases = [make_alias("a@icloud.com", "Newsletter")]
    lines = format_picker_lines(aliases)
    assert lines == ["Newsletter  a@icloud.com"]
    assert "\t" not in lines[0]


def test_picker_lines_distinguish_duplicate_labels():
    # Two aliases sharing a label must be tellable apart by their addresses.
    aliases = [
        make_alias("tarsus-probate0n@icloud.com", "pensies.com"),
        make_alias("beach_edgings.0i@icloud.com", "pensies.com"),
    ]
    lines = format_picker_lines(aliases)
    assert "tarsus-probate0n@icloud.com" in lines[0]
    assert "beach_edgings.0i@icloud.com" in lines[1]
    assert lines[0] != lines[1]


def test_parse_selection_matches_by_address():
    aliases = [make_alias("a@icloud.com", "News"), make_alias("b@icloud.com", "Shop")]
    selected = parse_picker_selection("Shop  b@icloud.com", aliases)
    assert selected is aliases[1]


def test_parse_selection_handles_spaced_labels():
    aliases = [make_alias("a@icloud.com", "Newsletter signup")]
    selected = parse_picker_selection("Newsletter signup  a@icloud.com", aliases)
    assert selected is aliases[0]


def test_parse_selection_returns_none_for_no_match():
    aliases = [make_alias("a@icloud.com", "News")]
    assert parse_picker_selection("", aliases) is None
    assert parse_picker_selection("Ghost  z@icloud.com", aliases) is None


def test_format_table_includes_label_and_address():
    aliases = [make_alias("a@icloud.com", "Newsletter")]
    table = format_table(aliases)
    assert "Newsletter" in table
    assert "a@icloud.com" in table


from hide_my_email import picker as picker_mod


def test_pick_alias_uses_fzf_when_available(monkeypatch):
    aliases = [make_alias("a@icloud.com", "News"), make_alias("b@icloud.com", "Shop")]
    captured = {}

    def fake_run_fzf(lines):
        captured["lines"] = lines
        return "Shop  b@icloud.com"

    monkeypatch.setattr(picker_mod, "_fzf_available", lambda: True)
    monkeypatch.setattr(picker_mod, "run_fzf", fake_run_fzf)

    selected = picker_mod.pick_alias(aliases)
    assert selected is aliases[1]
    assert captured["lines"] == ["News  a@icloud.com", "Shop  b@icloud.com"]


def test_run_fzf_searches_note_by_default_with_toggle_and_header(monkeypatch):
    captured = {}

    class FakeProc:
        returncode = 0
        stdout = "News  a@icloud.com\n"

    def fake_run(args, **kwargs):
        captured["args"] = args
        captured["input"] = kwargs.get("input")
        return FakeProc()

    monkeypatch.setattr(picker_mod.subprocess, "run", fake_run)
    result = picker_mod.run_fzf(["News  a@icloud.com"])

    args = captured["args"]
    assert args[0] == "fzf"
    assert "--nth=1" in args                                   # search note by default
    assert "--with-nth=1" in args                              # display note by default
    assert "--layout=reverse" in args                          # A at top, not reversed
    assert "--no-sort" in args                                 # stable order, no re-ranking
    assert any(a.startswith("--delimiter=") for a in args)     # field split present
    assert any(a.startswith("--header=") for a in args)        # help line present
    # Ctrl-T toggles both display and search of the address, options split by "|".
    toggle = next(a for a in args if a.startswith("--bind=ctrl-t:"))
    assert "change-nth(1..|1)" in toggle
    assert "change-with-nth(1..|1)" in toggle
    assert not any(a.startswith("--bind=ctrl-e") for a in args)  # Ctrl-E left as end-of-line
    assert any("ctrl-k:kill-line" in a for a in args)          # Emacs kill-line
    assert result == "News  a@icloud.com"


def test_run_fzf_returns_none_on_cancel(monkeypatch):
    class FakeProc:
        returncode = 130  # Esc / Ctrl-C
        stdout = ""

    monkeypatch.setattr(picker_mod.subprocess, "run", lambda *a, **k: FakeProc())
    assert picker_mod.run_fzf(["News  a@icloud.com"]) is None


def test_pick_alias_returns_none_when_fzf_cancelled(monkeypatch):
    aliases = [make_alias("a@icloud.com", "News")]
    monkeypatch.setattr(picker_mod, "_fzf_available", lambda: True)
    monkeypatch.setattr(picker_mod, "run_fzf", lambda lines: None)
    assert picker_mod.pick_alias(aliases) is None


def test_pick_alias_without_fzf_prints_table_and_returns_none(monkeypatch, capsys):
    aliases = [make_alias("a@icloud.com", "News")]
    monkeypatch.setattr(picker_mod, "_fzf_available", lambda: False)
    result = picker_mod.pick_alias(aliases)
    out = capsys.readouterr().out
    assert result is None
    assert "a@icloud.com" in out
