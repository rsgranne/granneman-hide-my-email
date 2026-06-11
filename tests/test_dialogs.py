import subprocess

from hide_my_email import dialogs as dlg


class FakeCompleted:
    def __init__(self, returncode=0, stdout=""):
        self.returncode = returncode
        self.stdout = stdout


def test_prompt_text_returns_entered_value(monkeypatch):
    captured = {}

    def fake_run(args, **kwargs):
        captured["args"] = args
        return FakeCompleted(returncode=0, stdout="Newsletter signup\n")

    monkeypatch.setattr(dlg.subprocess, "run", fake_run)
    assert dlg.prompt_text("Enter domain note") == "Newsletter signup"
    assert captured["args"][0] == "osascript"


def test_prompt_text_returns_none_on_cancel(monkeypatch):
    monkeypatch.setattr(
        dlg.subprocess, "run", lambda a, **k: FakeCompleted(returncode=1)
    )
    assert dlg.prompt_text("Enter domain note") is None


def test_prompt_2fa_returns_code(monkeypatch):
    monkeypatch.setattr(
        dlg.subprocess, "run", lambda a, **k: FakeCompleted(0, "123456\n")
    )
    assert dlg.prompt_2fa() == "123456"


def test_prompt_password_uses_hidden_answer(monkeypatch):
    captured = {}

    def fake_run(args, **kwargs):
        captured["script"] = " ".join(args)
        return FakeCompleted(0, "hunter2\n")

    monkeypatch.setattr(dlg.subprocess, "run", fake_run)
    assert dlg.prompt_password("me@example.com") == "hunter2"
    assert "hidden answer" in captured["script"]


def test_copy_to_clipboard_pipes_to_pbcopy(monkeypatch):
    captured = {}

    def fake_run(args, **kwargs):
        captured["args"] = args
        captured["input"] = kwargs.get("input")
        return FakeCompleted(0)

    monkeypatch.setattr(dlg.subprocess, "run", fake_run)
    dlg.copy_to_clipboard("a@icloud.com")
    assert captured["args"] == ["pbcopy"]
    assert captured["input"] == "a@icloud.com"


def test_confirm_returns_true_on_ok(monkeypatch):
    monkeypatch.setattr(dlg.subprocess, "run", lambda a, **k: FakeCompleted(0, "OK"))
    assert dlg.confirm("Delete this alias?") is True


def test_confirm_returns_false_on_cancel(monkeypatch):
    monkeypatch.setattr(dlg.subprocess, "run", lambda a, **k: FakeCompleted(1))
    assert dlg.confirm("Delete this alias?") is False
