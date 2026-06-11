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


def test_picker_lines_are_label_tab_address():
    aliases = [make_alias("a@icloud.com", "Newsletter")]
    lines = format_picker_lines(aliases)
    assert lines == ["Newsletter\ta@icloud.com"]


def test_parse_selection_matches_by_address():
    aliases = [make_alias("a@icloud.com", "News"), make_alias("b@icloud.com", "Shop")]
    selected = parse_picker_selection("Shop\tb@icloud.com", aliases)
    assert selected is aliases[1]


def test_parse_selection_returns_none_for_no_match():
    aliases = [make_alias("a@icloud.com", "News")]
    assert parse_picker_selection("", aliases) is None
    assert parse_picker_selection("Ghost\tz@icloud.com", aliases) is None


def test_format_table_includes_label_and_address():
    aliases = [make_alias("a@icloud.com", "Newsletter")]
    table = format_table(aliases)
    assert "Newsletter" in table
    assert "a@icloud.com" in table
