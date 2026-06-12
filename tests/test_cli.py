import pytest

from hide_my_email import cli


def test_build_parser_has_all_subcommands():
    parser = cli.build_parser()
    for sub in ("new", "list", "rm", "open"):
        args = parser.parse_args([sub])
        assert args.command == sub


def test_ls_is_an_alias_for_list():
    parser = cli.build_parser()
    args = parser.parse_args(["ls"])
    # argparse reports the alias used; it must route to the list handler.
    assert cli._COMMANDS[args.command] is cli.cmd_list


def test_help_renders_alias_with_comma():
    help_text = cli.build_parser().format_help()
    assert "list, ls" in help_text
    assert "list (ls)" not in help_text


def test_main_dispatches_to_command(monkeypatch):
    called = {}
    monkeypatch.setattr(cli, "load_config", lambda: object())
    monkeypatch.setattr(cli, "default_deps", lambda: object())
    monkeypatch.setattr(cli, "cmd_open",
                        lambda config, deps: called.__setitem__("open", True))
    assert cli.main(["open"]) == 0
    assert called["open"] is True


def test_main_reports_config_error_cleanly(monkeypatch, capsys):
    def boom():
        raise cli.ConfigError("no config")
    monkeypatch.setattr(cli, "load_config", boom)
    rc = cli.main(["list"])
    err = capsys.readouterr().err
    assert rc == 1
    assert "no config" in err


def test_main_open_works_without_config(monkeypatch):
    def boom():
        raise cli.ConfigError("no config")
    called = {}
    monkeypatch.setattr(cli, "load_config", boom)
    monkeypatch.setattr(cli, "default_deps", lambda: object())
    monkeypatch.setattr(cli, "cmd_open",
                        lambda config, deps: called.__setitem__("open", True))
    assert cli.main(["open"]) == 0
    assert called["open"] is True


def test_main_no_command_prints_help(capsys):
    rc = cli.main([])
    assert rc == 2
