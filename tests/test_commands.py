from hide_my_email import commands
from hide_my_email.commands import Deps
from hide_my_email.config import Config
from hide_my_email.picker import Alias


def cfg(tmp_path):
    return Config(apple_id="me@example.com", session_dir=tmp_path / "s",
                  warn_floor=500, warn_step=50)


def alias(hme, label, active=True):
    return Alias(hme=hme, label=label, note="", anonymous_id="id-" + hme,
                 is_active=active)


class FakeClient:
    def __init__(self, aliases=None, active=0):
        self._aliases = aliases or []
        self._active = active
        self.generated = "candidate@icloud.com"
        self.reserved = None
        self.removed = []

    def list(self):
        return self._aliases, self._active

    def generate(self):
        return self.generated

    def reserve(self, address, label, note=""):
        self.reserved = (address, label, note)
        return alias(address, label)

    def remove(self, anonymous_id):
        self.removed.append(anonymous_id)


def deps_with(client, **overrides):
    recorded = {"copied": [], "messages": [], "opened": False}

    base = dict(
        authenticate=lambda config: object(),
        make_client=lambda api: client,
        prompt_text=lambda prompt: "Domain note",
        confirm=lambda message: True,
        show_message=lambda message: recorded["messages"].append(message),
        copy_to_clipboard=lambda text: recorded["copied"].append(text),
        pick_alias=lambda aliases: aliases[0] if aliases else None,
        open_icloud_settings=lambda: recorded.__setitem__("opened", True),
    )
    base.update(overrides)
    return Deps(**base), recorded


def test_cmd_open_calls_sysopen(tmp_path):
    deps, recorded = deps_with(FakeClient())
    commands.cmd_open(cfg(tmp_path), deps)
    assert recorded["opened"] is True


def test_cmd_list_prints_count_and_copies_selection(tmp_path, capsys):
    client = FakeClient(aliases=[alias("a@icloud.com", "News")], active=272)
    deps, recorded = deps_with(client)

    commands.cmd_list(cfg(tmp_path), deps)

    out = capsys.readouterr().out
    assert "272 / 750" in out
    assert recorded["copied"] == ["a@icloud.com"]


def test_cmd_list_no_selection_copies_nothing(tmp_path):
    client = FakeClient(aliases=[alias("a@icloud.com", "News")], active=1)
    deps, recorded = deps_with(client, pick_alias=lambda aliases: None)
    commands.cmd_list(cfg(tmp_path), deps)
    assert recorded["copied"] == []


def test_cmd_new_generates_reserves_and_copies(tmp_path):
    client = FakeClient(aliases=[], active=10)
    deps, recorded = deps_with(client, prompt_text=lambda prompt: "Newsletter")

    commands.cmd_new(cfg(tmp_path), deps)

    assert client.reserved == ("candidate@icloud.com", "Newsletter", "")
    assert recorded["copied"] == ["candidate@icloud.com"]
    assert any("candidate@icloud.com" in m for m in recorded["messages"])


def test_cmd_new_cancelled_note_does_nothing(tmp_path):
    client = FakeClient(active=10)
    deps, recorded = deps_with(client, prompt_text=lambda prompt: None)
    commands.cmd_new(cfg(tmp_path), deps)
    assert client.reserved is None
    assert recorded["copied"] == []


def test_cmd_new_warns_near_cap(tmp_path):
    client = FakeClient(aliases=[], active=700)
    deps, recorded = deps_with(client, prompt_text=lambda prompt: "Note")
    commands.cmd_new(cfg(tmp_path), deps)
    assert any("remaining" in m for m in recorded["messages"])


def test_cmd_rm_confirms_then_removes(tmp_path):
    target = alias("a@icloud.com", "News")
    client = FakeClient(aliases=[target], active=272)
    deps, recorded = deps_with(client, pick_alias=lambda aliases: target,
                               confirm=lambda message: True)

    commands.cmd_rm(cfg(tmp_path), deps)

    assert client.removed == [target.anonymous_id]


def test_cmd_rm_aborts_when_not_confirmed(tmp_path):
    target = alias("a@icloud.com", "News")
    client = FakeClient(aliases=[target], active=272)
    deps, recorded = deps_with(client, pick_alias=lambda aliases: target,
                               confirm=lambda message: False)

    commands.cmd_rm(cfg(tmp_path), deps)

    assert client.removed == []


def test_cmd_rm_no_selection_does_nothing(tmp_path):
    client = FakeClient(aliases=[alias("a@icloud.com", "News")], active=272)
    deps, recorded = deps_with(client, pick_alias=lambda aliases: None)
    commands.cmd_rm(cfg(tmp_path), deps)
    assert client.removed == []


def test_create_config_interactively_writes_from_prompt(tmp_path):
    path = tmp_path / "config.toml"
    deps, _ = deps_with(FakeClient(), prompt_text=lambda prompt: "me@icloud.com")

    returned = commands.create_config_interactively(deps, path=path)

    assert returned == path
    assert 'apple_id = "me@icloud.com"' in path.read_text(encoding="utf-8")


def test_create_config_interactively_aborts_on_blank(tmp_path):
    path = tmp_path / "config.toml"
    deps, _ = deps_with(FakeClient(), prompt_text=lambda prompt: None)

    returned = commands.create_config_interactively(deps, path=path)

    assert returned is None
    assert not path.exists()


def test_cmd_init_writes_config_when_absent(tmp_path):
    path = tmp_path / "config.toml"
    deps, recorded = deps_with(FakeClient(), prompt_text=lambda prompt: "me@icloud.com")

    commands.cmd_init(deps, path=path)

    assert 'apple_id = "me@icloud.com"' in path.read_text(encoding="utf-8")
    assert any("me@icloud.com" in m or str(path) in m for m in recorded["messages"])


def test_cmd_init_confirms_before_overwriting_existing(tmp_path):
    path = tmp_path / "config.toml"
    path.write_text('apple_id = "old@icloud.com"\n', encoding="utf-8")
    prompted = []
    deps, _ = deps_with(
        FakeClient(),
        confirm=lambda message: False,
        prompt_text=lambda prompt: prompted.append(prompt) or "new@icloud.com",
    )

    commands.cmd_init(deps, path=path)

    # Declined the overwrite: file untouched and we never asked for an Apple ID.
    assert path.read_text(encoding="utf-8") == 'apple_id = "old@icloud.com"\n'
    assert prompted == []


def test_cmd_init_overwrites_when_confirmed(tmp_path):
    path = tmp_path / "config.toml"
    path.write_text('apple_id = "old@icloud.com"\n', encoding="utf-8")
    deps, _ = deps_with(
        FakeClient(),
        confirm=lambda message: True,
        prompt_text=lambda prompt: "new@icloud.com",
    )

    commands.cmd_init(deps, path=path)

    assert 'apple_id = "new@icloud.com"' in path.read_text(encoding="utf-8")
