"""Global hotkey listener using the `keyboard` library.

Decoupled from Qt: emits plain Python callbacks. The GUI wraps these
in Qt signals so callbacks always run on the main thread.
"""

from __future__ import annotations

import logging
from typing import Callable

import keyboard

log = logging.getLogger(__name__)

Listener = Callable[[], None]


class HotkeyManager:
    def __init__(self) -> None:
        self._on_start: Listener | None = None
        self._on_stop: Listener | None = None
        keyboard.on_press(self._dispatch)

    def set_handlers(self, on_start: Listener, on_stop: Listener) -> None:
        self._on_start = on_start
        self._on_stop = on_stop

    def _dispatch(self, event) -> None:
        name = event.name
        if name == "f8" and self._on_start is not None:
            log.debug("hotkey F8 -> start")
            self._on_start()
        elif name == "f9" and self._on_stop is not None:
            log.debug("hotkey F9 -> stop")
            self._on_stop()
