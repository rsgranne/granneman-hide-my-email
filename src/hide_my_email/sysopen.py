import subprocess

# Lands on the iCloud settings page; Hide My Email is one click away.
# NOTE (verify live): confirm this anchor still lands on iCloud on the installed
# macOS version. If Apple renames the pane, only this constant changes.
ICLOUD_SETTINGS_URL = (
    "x-apple.systempreferences:com.apple.systempreferences.AppleIDSettings?iCloud"
)


def open_icloud_settings() -> None:
    # killall returns non-zero if the app is not running; that is fine, ignore it.
    subprocess.run(["killall", "System Settings"], capture_output=True)
    subprocess.run(["open", ICLOUD_SETTINGS_URL])
