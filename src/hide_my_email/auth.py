import keyring as _keyring

from hide_my_email import dialogs
from hide_my_email.client import HmeClient
from hide_my_email.config import Config

SERVICE = "hide-my-email"


class AuthError(Exception):
    """Authentication failed or was cancelled, or the HME service is unavailable."""


def get_password(apple_id: str, *, keyring=_keyring) -> str | None:
    return keyring.get_password(SERVICE, apple_id)


def set_password(apple_id: str, password: str, *, keyring=_keyring) -> None:
    keyring.set_password(SERVICE, apple_id, password)


def _default_api_factory(apple_id, password, cookie_directory):
    from pyicloud import PyiCloudService

    return PyiCloudService(
        apple_id, password, cookie_directory=str(cookie_directory)
    )


def authenticate(
    config: Config,
    *,
    keyring=_keyring,
    api_factory=_default_api_factory,
    prompt_2fa=dialogs.prompt_2fa,
    prompt_password=dialogs.prompt_password,
):
    password = keyring.get_password(SERVICE, config.apple_id)
    if not password:
        password = prompt_password(config.apple_id)
        if not password:
            raise AuthError("No Apple ID password provided.")
        keyring.set_password(SERVICE, config.apple_id, password)

    config.session_dir.mkdir(parents=True, exist_ok=True)
    api = api_factory(config.apple_id, password, config.session_dir)

    if getattr(api, "requires_2fa", False):
        code = prompt_2fa()
        if not code:
            raise AuthError("Two-factor code entry was cancelled.")
        if not api.validate_2fa_code(code):
            raise AuthError("Two-factor code was rejected.")
        api.trust_session()

    return api


def hme_client(api) -> HmeClient:
    """Build the HME client from pyicloud's built-in service."""
    from pyicloud.exceptions import PyiCloudServiceUnavailable

    try:
        service = api.hidemyemail
    except PyiCloudServiceUnavailable as exc:
        raise AuthError(
            "Hide My Email is unavailable for this account — iCloud+ may be inactive."
        ) from exc
    return HmeClient(service)
