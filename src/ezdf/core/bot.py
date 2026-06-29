"""MarketBot — connects strategy decisions to side-effecting executors.

Threading: this class is meant to be run from a QThread. It exposes thread-safe
setters for params and running state. The thread reads state at the top of
each tick, then runs to completion before checking again.
"""

from __future__ import annotations

import logging
import threading
import time
from copy import deepcopy
from dataclasses import dataclass
from typing import Optional

from ezdf.config.models import BotConfig, BotMode, Point
from ezdf.input.mouse import click_at, click_pixel, move_to, press_key
from ezdf.strategies import (
    Action,
    ActionKind,
    BuyStrategy,
    TickState,
    build_strategy,
)
from ezdf.strategies.base import TickState as _TickState  # noqa: F401
from ezdf.vision.capture import capture_region
from ezdf.vision.ocr import OCREngine  # noqa: F401

log = logging.getLogger(__name__)


@dataclass
class _MousePos:
    x: int
    y: int


class MarketBot:
    """Stateful orchestrator. Construct once, drive `tick()` from a worker thread."""

    def __init__(self, ocr: OCREngine) -> None:
        self._ocr = ocr
        self._config = BotConfig()
        self._config_lock = threading.Lock()
        self._running = False
        self._running_lock = threading.Lock()
        self._mouse_pos: Optional[_MousePos] = None
        self._mouse_lock = threading.Lock()

        # Per-loop transient state
        self._strategy: BuyStrategy = build_strategy(self._config)
        self._first_loop = True
        self._last_buy_count = 0
        self._balance_half_coin: Optional[int] = None
        self._remaining_buys = self._config.target_buy_count

    # ---------- thread-safe setters ----------
    def update_config(self, config: BotConfig) -> None:
        with self._config_lock:
            self._config = config.model_copy(deep=True)
            self._strategy = build_strategy(self._config)
        log.info(
            "config updated: mode=%s ideal=%d max=%d gap=%dms target=%d dry=%s",
            config.mode.value,
            config.ideal_price,
            config.unacceptable_price,
            config.loop_gap_ms,
            config.target_buy_count,
            config.dry_run,
        )

    def set_running(self, running: bool) -> None:
        with self._running_lock:
            was_running = self._running
            self._running = running
        if running and not was_running:
            self._first_loop = True
            self._last_buy_count = 0
            self._balance_half_coin = None
            with self._config_lock:
                self._remaining_buys = self._config.target_buy_count
            log.info("loop started")
        elif not running and was_running:
            log.info("loop stopped")

    def is_running(self) -> bool:
        with self._running_lock:
            return self._running

    def record_mouse_position(self) -> None:
        from ezdf.input.mouse import get_position_pixel

        x, y = get_position_pixel()
        with self._mouse_lock:
            self._mouse_pos = _MousePos(x=x, y=y)
        log.info("anchored mouse at (%d, %d)", x, y)

    # ---------- main loop ----------
    def run_forever(self) -> None:
        while True:
            if not self.is_running():
                time.sleep(0.1)
                self._first_loop = True
                continue
            try:
                self._tick()
            except _RecognitionError as e:
                log.warning("recognition failed: %s, free-refreshing", e)
                self._free_refresh()
            except Exception as e:
                log.exception("tick failed: %s", e)
            with self._config_lock:
                gap = self._config.loop_gap_ms
            time.sleep(gap / 1000.0)

    def _tick(self) -> None:
        with self._config_lock:
            cfg = self._config.model_copy(deep=True)
            strategy = self._strategy

        with self._mouse_lock:
            mouse = self._mouse_pos
        if mouse is None:
            log.warning("no mouse anchor; press F8 with cursor over item")
            self.set_running(False)
            return

        click_pixel(mouse.x, mouse.y, clicks=1)

        price = self._read_price(cfg)
        state = TickState(
            lowest_price=price,
            ideal_price=cfg.ideal_price,
            unacceptable_price=cfg.unacceptable_price,
            is_first_loop=self._first_loop,
            remaining_buys=self._remaining_buys,
        )
        action = strategy.decide(state)
        log.info(
            "price=%d -> %s (count=%d) — %s",
            price,
            action.kind.value,
            action.count,
            action.reason,
        )

        if cfg.dry_run:
            log.info("[dry-run] skipping execution")
        else:
            self._execute(action, cfg, mouse)

        self._first_loop = False
        if action.kind is ActionKind.STOP:
            self.set_running(False)

    def _read_price(self, cfg: BotConfig) -> int:
        """Return the lowest price. In half-coin mode, fall back to OCR if
        the balance-delta calculation can't be performed yet."""
        if (
            cfg.mode is BotMode.HALF_COIN
            and not self._first_loop
            and self._last_buy_count > 0
            and self._balance_half_coin is not None
        ):
            try:
                previous = self._balance_half_coin
                current = self._read_balance(cfg)
                delta_per_unit = (previous - current) // self._last_buy_count
                if delta_per_unit > 0:
                    log.debug("price from half-coin delta: %d", delta_per_unit)
                    return delta_per_unit
                log.debug("half-coin delta was zero — likely failed purchase, falling back to OCR")
            except Exception as e:
                log.warning("half-coin read failed (%s), falling back to OCR", e)
        return self._read_price_ocr(cfg)

    def _read_price_ocr(self, cfg: BotConfig) -> int:
        rect = (
            cfg.layout.price_rect_convertible
            if cfg.is_convertible
            else cfg.layout.price_rect_nonconvertible
        )
        img = capture_region(rect)
        price = self._ocr.read_int(img)
        if price is None:
            raise _RecognitionError("price OCR returned no integer")
        return price

    def _read_balance(self, cfg: BotConfig) -> int:
        move_to(cfg.layout.balance_anchor)
        img = capture_region(cfg.layout.balance_half_coin_rect)
        value = self._ocr.read_int(img)
        if value is None:
            raise _RecognitionError("balance OCR returned no integer")
        self._balance_half_coin = value
        return value

    def _execute(self, action: Action, cfg: BotConfig, mouse: _MousePos) -> None:
        if action.kind is ActionKind.BUY or action.kind is ActionKind.REFRESH:
            self._click_quantity(cfg, action.count)
            self._click_buy_button(cfg)
            self._last_buy_count = action.count
            if action.kind is ActionKind.BUY and cfg.mode is BotMode.KEY:
                self._remaining_buys -= 1
        elif action.kind is ActionKind.FREE_REFRESH:
            self._free_refresh(mouse)
            self._last_buy_count = 0
        elif action.kind is ActionKind.STOP:
            log.info("strategy requested stop")
        # NOOP: nothing to do

    def _click_quantity(self, cfg: BotConfig, count: int) -> None:
        count = max(1, min(200, count))
        slider_min = cfg.layout.quantity_slider_min
        slider_max = cfg.layout.quantity_slider_max
        # linear interpolation along x
        x = (count - 1) / 200.0 * (slider_max.x - slider_min.x) + slider_min.x
        y = slider_min.y
        if cfg.is_convertible:
            y += cfg.layout.convertible_y_offset
        click_at(Point(x=x, y=y))

    def _click_buy_button(self, cfg: BotConfig) -> None:
        pos = cfg.layout.buy_button
        if cfg.is_convertible:
            pos = Point(x=pos.x, y=pos.y + cfg.layout.convertible_y_offset)
        click_at(pos)

    def _free_refresh(self, mouse: Optional[_MousePos] = None) -> None:
        press_key("esc")
        if mouse is None:
            with self._mouse_lock:
                mouse = self._mouse_pos
        if mouse is not None:
            click_pixel(mouse.x, mouse.y)


class _RecognitionError(RuntimeError):
    pass
