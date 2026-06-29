"""JSON-backed config persistence under %APPDATA%/EZDeltaForce/."""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path

from ezdf.config.models import BotConfig

log = logging.getLogger(__name__)


def default_config_dir() -> Path:
    appdata = os.environ.get("APPDATA")
    base = Path(appdata) if appdata else Path.home() / ".config"
    return base / "EZDeltaForce"


class ConfigStore:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or (default_config_dir() / "config.json")

    def load(self) -> BotConfig:
        if not self.path.exists():
            log.info("no config file at %s, using defaults", self.path)
            return BotConfig()
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            return BotConfig.model_validate(data)
        except (json.JSONDecodeError, ValueError) as e:
            log.warning("config file invalid (%s), using defaults", e)
            return BotConfig()

    def save(self, config: BotConfig) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            config.model_dump_json(indent=2), encoding="utf-8"
        )
        log.debug("config saved to %s", self.path)
