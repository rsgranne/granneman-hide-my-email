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


def test_build_parser_has_init_subcommand():
    parser = cli.build_parser()
    assert parser.parse_args(["init"]).command == "init"


def test_main_init_dispatches_to_cmd_init(monkeypatch):
    called = {}
    monkeypatch.setattr(cli, "cmd_init", lambda deps: called.__setitem__("init", True))
    monkeypatch.setattr(cli, "default_deps", lambda: object())

    def boom():
        raise AssertionError("init must not need an existing config")

    monkeypatch.setattr(cli, "load_config", boom)
    assert cli.main(["init"]) == 0
    assert called["init"] is True


def test_main_first_run_creates_config_then_runs(monkeypatch):
    cfg = object()
    state = {"loads": 0}

    def fake_load():
        state["loads"] += 1
        if state["loads"] == 1:
            raise cli.ConfigNotFound("missing")
        return cfg

    ran = {}
    monkeypatch.setattr(cli, "load_config", fake_load)
    monkeypatch.setattr(cli, "default_deps", lambda: object())
    monkeypatch.setattr(
        cli, "create_config_interactively",
        lambda deps: ran.__setitem__("created", True) or object(),
    )
    monkeypatch.setitem(
        cli._COMMANDS, "list",
        lambda config, deps: ran.__setitem__("config", config),
    )

    assert cli.main(["list"]) == 0
    assert ran["created"] is True
    assert ran["config"] is cfg


def test_main_first_run_aborts_when_setup_cancelled(monkeypatch, capsys):
    def boom():
        raise cli.ConfigNotFound("missing")

    monkeypatch.setattr(cli, "load_config", boom)
    monkeypatch.setattr(cli, "default_deps", lambda: object())
    monkeypatch.setattr(cli, "create_config_interactively", lambda deps: None)

    rc = cli.main(["list"])
    assert rc == 1
