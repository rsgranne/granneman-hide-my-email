import tomllib
from dataclasses import dataclass
from pathlib import Path

DEFAULT_CONFIG_PATH = Path.home() / ".config" / "hide-my-email" / "config.toml"


class ConfigError(Exception):
    """Raised when the config file is missing or invalid."""


@dataclass(frozen=True)
class Config:
    apple_id: str
    session_dir: Path
    warn_floor: int = 500
    warn_step: int = 50


def load_config(path: Path = DEFAULT_CONFIG_PATH) -> Config:
    if not path.exists():
        raise ConfigError(
            f"No config file at {path}. Create it with: apple_id = \"you@example.com\""
        )
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        raise ConfigError(f"Invalid TOML in {path}: {exc}") from exc

    apple_id = data.get("apple_id")
    if not apple_id:
        raise ConfigError(f"Missing required `apple_id` in {path}")

    return Config(
        apple_id=apple_id,
        session_dir=path.parent / "session",
        warn_floor=int(data.get("warn_floor", 500)),
        warn_step=int(data.get("warn_step", 50)),
    )
