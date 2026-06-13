from pathlib import Path

import pytest

from hide_my_email import config as cfgmod
from hide_my_email.config import Config, ConfigError, ConfigNotFound, load_config


def write_config(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "config.toml"
    path.write_text(text, encoding="utf-8")
    return path


def test_loads_apple_id_and_defaults(tmp_path):
    path = write_config(tmp_path, 'apple_id = "me@example.com"\n')
    cfg = load_config(path)
    assert cfg.apple_id == "me@example.com"
    assert cfg.warn_floor == 500
    assert cfg.warn_step == 50
    assert cfg.session_dir == path.parent / "session"


def test_overrides_thresholds(tmp_path):
    path = write_config(
        tmp_path,
        'apple_id = "me@example.com"\nwarn_floor = 600\nwarn_step = 25\n',
    )
    cfg = load_config(path)
    assert cfg.warn_floor == 600
    assert cfg.warn_step == 25


def test_missing_file_raises_configerror(tmp_path):
    with pytest.raises(ConfigError):
        load_config(tmp_path / "nope.toml")


def test_missing_file_raises_config_not_found(tmp_path):
    # ConfigNotFound is a ConfigError subtype so the CLI can distinguish
    # "never set up" (offer to create it) from "malformed" (report and stop).
    with pytest.raises(ConfigNotFound):
        load_config(tmp_path / "nope.toml")


def test_render_config_includes_apple_id_and_commented_thresholds():
    text = cfgmod.render_config("me@example.com")
    assert 'apple_id = "me@example.com"' in text
    # The cap-warning knobs ship commented out so defaults stay in effect.
    assert "# warn_floor = 500" in text
    assert "# warn_step  = 50" in text


def test_write_config_roundtrips_through_load_config(tmp_path):
    # Parent directory does not exist yet — write_config must create it.
    path = tmp_path / "hide-my-email" / "config.toml"
    returned = cfgmod.write_config("me@example.com", path)
    assert returned == path
    assert path.exists()
    cfg = load_config(path)
    assert cfg.apple_id == "me@example.com"
    assert cfg.warn_floor == 500
    assert cfg.warn_step == 50


def test_missing_apple_id_raises_configerror(tmp_path):
    path = write_config(tmp_path, "warn_floor = 500\n")
    with pytest.raises(ConfigError):
        load_config(path)
