import tomllib
from dataclasses import dataclass
from pathlib import Path

DEFAULT_CONFIG_PATH = Path.home() / ".config" / "hide-my-email" / "config.toml"


class ConfigError(Exception):
    """Raised when the config file is missing or invalid."""


class ConfigNotFound(ConfigError):
    """Raised specifically when the config file does not exist yet.

    A subtype of ConfigError so callers that only care about "something is
    wrong" still catch it, while the CLI can single it out to offer first-run
    setup instead of treating it as a malformed-config error.
    """


@dataclass(frozen=True)
class Config:
    apple_id: str
    session_dir: Path
    warn_floor: int = 500
    warn_step: int = 50


def render_config(apple_id: str) -> str:
    """Return the text of a fresh config.toml for the given Apple ID."""
    return (
        f'apple_id = "{apple_id}"\n'
        "\n"
        "# Optional — when to start warning about the 750-alias cap:\n"
        "# warn_floor = 500   # start warning at this many active aliases\n"
        "# warn_step  = 50    # warn each time you cross this step at/above the floor\n"
    )


def write_config(apple_id: str, path: Path = DEFAULT_CONFIG_PATH) -> Path:
    """Write a fresh config.toml (creating parent dirs) and return its path."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_config(apple_id), encoding="utf-8")
    return path


def load_config(path: Path = DEFAULT_CONFIG_PATH) -> Config:
    if not path.exists():
        raise ConfigNotFound(
            f"No config file at {path}. Run `hme init` to create one."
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
