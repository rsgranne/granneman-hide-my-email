import pytest
from pyicloud.exceptions import PyiCloudServiceUnavailable

from hide_my_email import auth
from hide_my_email.client import HmeClient
from hide_my_email.config import Config


def make_config(tmp_path):
    return Config(
        apple_id="me@example.com",
        session_dir=tmp_path / "session",
        warn_floor=500,
        warn_step=50,
    )


class FakeKeyring:
    def __init__(self, stored=None):
        self.store = dict(stored or {})

    def get_password(self, service, user):
        return self.store.get((service, user))

    def set_password(self, service, user, password):
        self.store[(service, user)] = password


class FakeApi:
    def __init__(self, requires_2fa=False, service=None, unavailable=False):
        self.requires_2fa = requires_2fa
        self.validated = None
        self.trusted = False
        self._service = service if service is not None else object()
        self._unavailable = unavailable

    def validate_2fa_code(self, code):
        self.validated = code
        self.requires_2fa = False
        return True

    def trust_session(self):
        self.trusted = True

    @property
    def hidemyemail(self):
        if self._unavailable:
            raise PyiCloudServiceUnavailable("Hide My Email service not available")
        return self._service


def test_get_password_reads_keychain(tmp_path):
    kr = FakeKeyring({("hide-my-email", "me@example.com"): "secret"})
    assert auth.get_password("me@example.com", keyring=kr) == "secret"


def test_authenticate_no_2fa_returns_api(tmp_path):
    cfg = make_config(tmp_path)
    kr = FakeKeyring({("hide-my-email", "me@example.com"): "secret"})
    created = {}

    def fake_factory(apple_id, password, cookie_directory):
        created["args"] = (apple_id, password, cookie_directory)
        return FakeApi(requires_2fa=False)

    api = auth.authenticate(cfg, keyring=kr, api_factory=fake_factory,
                            prompt_2fa=lambda: "000000")
    assert isinstance(api, FakeApi)
    assert created["args"][0] == "me@example.com"
    assert created["args"][1] == "secret"


def test_authenticate_prompts_and_validates_2fa(tmp_path):
    cfg = make_config(tmp_path)
    kr = FakeKeyring({("hide-my-email", "me@example.com"): "secret"})
    fake = FakeApi(requires_2fa=True)

    auth.authenticate(
        cfg, keyring=kr,
        api_factory=lambda *a, **k: fake,
        prompt_2fa=lambda: "654321",
    )
    assert fake.validated == "654321"
    assert fake.trusted is True


def test_authenticate_raises_when_2fa_cancelled(tmp_path):
    cfg = make_config(tmp_path)
    kr = FakeKeyring({("hide-my-email", "me@example.com"): "secret"})
    fake = FakeApi(requires_2fa=True)
    with pytest.raises(auth.AuthError):
        auth.authenticate(
            cfg, keyring=kr,
            api_factory=lambda *a, **k: fake,
            prompt_2fa=lambda: None,
        )


def test_authenticate_prompts_for_password_when_missing(tmp_path):
    cfg = make_config(tmp_path)
    kr = FakeKeyring()
    prompted = {}

    def fake_prompt_password(apple_id):
        prompted["apple_id"] = apple_id
        return "typed-secret"

    auth.authenticate(
        cfg, keyring=kr,
        api_factory=lambda *a, **k: FakeApi(),
        prompt_2fa=lambda: "000000",
        prompt_password=fake_prompt_password,
    )
    assert prompted["apple_id"] == "me@example.com"
    assert kr.get_password("hide-my-email", "me@example.com") == "typed-secret"


def test_hme_client_wraps_hidemyemail_service():
    sentinel = object()
    client = auth.hme_client(FakeApi(service=sentinel))
    assert isinstance(client, HmeClient)
    assert client._service is sentinel


def test_hme_client_raises_autherror_when_unavailable():
    with pytest.raises(auth.AuthError):
        auth.hme_client(FakeApi(unavailable=True))


def test_real_pyicloud_service_is_importable():
    # Every other test injects a fake api_factory, so nothing else exercises
    # the lazy import in _default_api_factory. pyicloud 2.7.0 imports rich at
    # load time while listing it only as an optional extra.
    from pyicloud import PyiCloudService  # noqa: F401
