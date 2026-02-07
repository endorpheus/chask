"""Configuration management for Chask."""

import sys
from pathlib import Path
from typing import Any

import tomli_w

if sys.version_info >= (3, 11):
    import tomllib
else:
    import tomli as tomllib


DEFAULT_CONFIG = {
    "provider": "g4f",
    "model": "deepseek",
    "theme": "monokai",
    "markdown": True,
    "history_size": 1000,
}


class Config:
    """Application configuration."""

    def __init__(self) -> None:
        self.config_dir = Path.home() / ".config" / "chask"
        self.config_file = self.config_dir / "config.toml"
        self.db_file = self.config_dir / "chask.db"
        self.history_file = self.config_dir / "history"
        self._config: dict[str, Any] = {}
        self._ensure_dirs()
        self._load()

    def _ensure_dirs(self) -> None:
        """Create config directory if it doesn't exist."""
        self.config_dir.mkdir(parents=True, exist_ok=True)

    def _load(self) -> None:
        """Load configuration from file."""
        if self.config_file.exists():
            with open(self.config_file, "rb") as f:
                self._config = tomllib.load(f)
        else:
            self._config = DEFAULT_CONFIG.copy()
            self._save()

    def _save(self) -> None:
        """Save configuration to file."""
        with open(self.config_file, "wb") as f:
            tomli_w.dump(self._config, f)

    def get(self, key: str, default: Any = None) -> Any:
        """Get a configuration value."""
        return self._config.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """Set a configuration value."""
        self._config[key] = value
        self._save()

    @property
    def provider(self) -> str:
        """Current provider name."""
        return self.get("provider", DEFAULT_CONFIG["provider"])

    @provider.setter
    def provider(self, value: str) -> None:
        self.set("provider", value)

    @property
    def model(self) -> str:
        """Current model name."""
        return self.get("model", DEFAULT_CONFIG["model"])

    @model.setter
    def model(self, value: str) -> None:
        self.set("model", value)

    @property
    def markdown_enabled(self) -> bool:
        """Whether markdown rendering is enabled."""
        return self.get("markdown", DEFAULT_CONFIG["markdown"])

    @property
    def history_size(self) -> int:
        """Maximum history entries."""
        return self.get("history_size", DEFAULT_CONFIG["history_size"])


config = Config()
