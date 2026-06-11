from hide_my_email import sysopen


def test_open_quits_settings_then_opens_url(monkeypatch):
    calls = []

    def fake_run(args, **kwargs):
        calls.append(args)
        class R:
            returncode = 0
        return R()

    monkeypatch.setattr(sysopen.subprocess, "run", fake_run)
    sysopen.open_icloud_settings()

    assert calls[0][0] == "killall"
    assert calls[0][1] == "System Settings"
    assert calls[1][0] == "open"
    assert calls[1][1] == sysopen.ICLOUD_SETTINGS_URL


def test_open_continues_if_settings_not_running(monkeypatch):
    calls = []

    def fake_run(args, **kwargs):
        calls.append(args)
        class R:
            returncode = 1 if args[0] == "killall" else 0
        return R()

    monkeypatch.setattr(sysopen.subprocess, "run", fake_run)
    sysopen.open_icloud_settings()  # should not raise
    assert any(a[0] == "open" for a in calls)
