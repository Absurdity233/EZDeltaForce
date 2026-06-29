"""Strategy base classes and the Action/State dataclasses.

The strategy layer is the heart of the refactor. The original code interleaved
purchase decisions, side effects, and threading concerns in one nested if/else.
Here we split it into:

  - State: pure data, what the strategy sees this tick
  - Action: pure data, what the strategy wants to happen
  - BuyStrategy: pure decision function `decide(state) -> Action`

The executor (core/bot.py) is the only place that touches the mouse, OCR, or
config. This makes the decision logic trivially unit-testable.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import Optional


class ActionKind(str, Enum):
    BUY = "buy"             # buy `count` units at current price
    REFRESH = "refresh"     # paid refresh by buying `count` units (typically 31)
    FREE_REFRESH = "free_refresh"  # exit & re-enter item page
    STOP = "stop"           # end the loop (target reached)
    NOOP = "noop"           # skip this tick


@dataclass(frozen=True)
class Action:
    kind: ActionKind
    count: int = 0
    reason: str = ""


@dataclass(frozen=True)
class TickState:
    """Information visible to a strategy on each loop iteration."""
    lowest_price: int
    ideal_price: int
    unacceptable_price: int
    is_first_loop: bool
    remaining_buys: int  # only meaningful for key mode


class BuyStrategy(ABC):
    @abstractmethod
    def decide(self, state: TickState) -> Action: ...

    @property
    @abstractmethod
    def needs_unacceptable_price(self) -> bool: ...
