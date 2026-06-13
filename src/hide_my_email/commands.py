from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from hide_my_email import auth, dialogs, sysopen
from hide_my_email.capacity import count_label, should_warn, warning_message
from hide_my_email.config import DEFAULT_CONFIG_PATH, Config, write_config
from hide_my_email.picker import pick_alias
from hide_my_email.spinner import Spinner


@dataclass
class Deps:
    authenticate: Callable
    make_client: Callable
    prompt_text: Callable
    confirm: Callable
    show_message: Callable
    copy_to_clipboard: Callable
    pick_alias: Callable
    open_icloud_settings: Callable


def default_deps() -> Deps:
    return Deps(
        authenticate=lambda config: auth.authenticate(config),
        make_client=auth.hme_client,
        prompt_text=dialogs.prompt_text,
        confirm=dialogs.confirm,
        show_message=dialogs.show_message,
        copy_to_clipboard=dialogs.copy_to_clipboard,
        pick_alias=pick_alias,
        open_icloud_settings=sysopen.open_icloud_settings,
    )


def create_config_interactively(deps: Deps, *, path: Path = DEFAULT_CONFIG_PATH):
    """Prompt for an Apple ID and write a fresh config; return the path or None."""
    apple_id = deps.prompt_text("Enter your Apple ID (e.g. you@icloud.com)")
    if not apple_id:
        return None
    return write_config(apple_id, path)


def cmd_init(deps: Deps, *, path: Path = DEFAULT_CONFIG_PATH) -> None:
    if path.exists() and not deps.confirm(
        f"A config already exists at {path}. Replace it?"
    ):
        return
    created = create_config_interactively(deps, path=path)
    if created is None:
        return
    deps.show_message(
        f"Saved your Apple ID to {created}.\n"
        "Run `hme new` to create your first alias."
    )


def cmd_open(config: Config, deps: Deps) -> None:
    deps.open_icloud_settings()


def cmd_list(config: Config, deps: Deps) -> None:
    with Spinner():
        api = deps.authenticate(config)
        client = deps.make_client(api)
        aliases, active = client.list()
    print(count_label(active))
    selected = deps.pick_alias(aliases)
    if selected is not None:
        deps.copy_to_clipboard(selected.hme)
        print(f"Copied {selected.hme} to the clipboard.")


def cmd_rm(config: Config, deps: Deps) -> None:
    with Spinner():
        api = deps.authenticate(config)
        client = deps.make_client(api)
        aliases, _ = client.list()
    selected = deps.pick_alias(aliases)
    if selected is None:
        return
    if not deps.confirm(f"Permanently delete {selected.hme} ({selected.label})?"):
        return
    with Spinner(("Deactivating", "Deleting", "Reclaiming your slot")):
        client.remove(selected.anonymous_id)
        _, active = client.list()
    print(f"Removed {selected.hme}. Now at {count_label(active)}.")


def cmd_new(config: Config, deps: Deps) -> None:
    note = deps.prompt_text("Enter the site's domain name for this alias (e.g. example.com)")
    if not note:
        return
    with Spinner(("Reaching out to iCloud", "Reserving your new alias", "Cogitating")):
        api = deps.authenticate(config)
        client = deps.make_client(api)
        address = client.generate()
        alias = client.reserve(address, note, "")
        deps.copy_to_clipboard(alias.hme)
        _, active = client.list()

    message = f"Created {alias.hme}\nLabel: {alias.label}\nCopied to the clipboard."
    if should_warn(active, warn_floor=config.warn_floor, warn_step=config.warn_step):
        message += "\n\n" + warning_message(active)
    deps.show_message(message)
