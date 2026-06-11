from dataclasses import dataclass
from typing import Callable

from hide_my_email import auth, dialogs, sysopen
from hide_my_email.capacity import count_label, should_warn, warning_message
from hide_my_email.config import Config
from hide_my_email.picker import pick_alias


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


def cmd_open(config: Config, deps: Deps) -> None:
    deps.open_icloud_settings()


def cmd_list(config: Config, deps: Deps) -> None:
    api = deps.authenticate(config)
    client = deps.make_client(api)
    aliases, active = client.list()
    print(count_label(active))
    selected = deps.pick_alias(aliases)
    if selected is not None:
        deps.copy_to_clipboard(selected.hme)
        print(f"Copied {selected.hme} to the clipboard.")
