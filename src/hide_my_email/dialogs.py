import subprocess

TITLE = "Hide My Email"


def _osascript(script: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["osascript", "-e", script],
        capture_output=True,
        text=True,
    )


def _q(text: str) -> str:
    """Escape a string for embedding in an AppleScript double-quoted literal."""
    return text.replace("\\", "\\\\").replace('"', '\\"')


def prompt_text(prompt: str, *, title: str = TITLE, default: str = "") -> str | None:
    script = (
        f'text returned of (display dialog "{_q(prompt)}" '
        f'default answer "{_q(default)}" with title "{_q(title)}")'
    )
    proc = _osascript(script)
    if proc.returncode != 0:
        return None
    return proc.stdout.strip()


def prompt_password(apple_id: str, *, title: str = TITLE) -> str | None:
    prompt = f"Apple ID password for {apple_id}"
    script = (
        f'text returned of (display dialog "{_q(prompt)}" '
        f'default answer "" with hidden answer with title "{_q(title)}")'
    )
    proc = _osascript(script)
    if proc.returncode != 0:
        return None
    return proc.stdout.strip()


def prompt_2fa(*, title: str = TITLE) -> str | None:
    script = (
        f'text returned of (display dialog "Enter the 6-digit Apple verification code" '
        f'default answer "" with title "{_q(title)}")'
    )
    proc = _osascript(script)
    if proc.returncode != 0:
        return None
    return proc.stdout.strip()


def confirm(message: str, *, title: str = TITLE) -> bool:
    script = (
        f'display dialog "{_q(message)}" with title "{_q(title)}" '
        f'buttons {{"Cancel", "OK"}} default button "Cancel"'
    )
    return _osascript(script).returncode == 0


def show_message(message: str, *, title: str = TITLE) -> None:
    script = (
        f'display dialog "{_q(message)}" with title "{_q(title)}" '
        f'buttons {{"OK"}} default button "OK"'
    )
    _osascript(script)


def copy_to_clipboard(text: str) -> None:
    subprocess.run(["pbcopy"], input=text, text=True)
