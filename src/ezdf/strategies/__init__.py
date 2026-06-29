"""Purchase-decision strategies."""

from ezdf.config.models import BotConfig, BotMode
from ezdf.strategies.base import Action, ActionKind, BuyStrategy, TickState
from ezdf.strategies.halfcoin import HalfCoinStrategy
from ezdf.strategies.key import KeyStrategy
from ezdf.strategies.normal import NormalStrategy


def build_strategy(config: BotConfig) -> BuyStrategy:
    if config.mode == BotMode.KEY:
        return KeyStrategy()
    if config.mode == BotMode.HALF_COIN:
        return HalfCoinStrategy(
            refresh_count=config.refresh_buy_count,
            bulk_count=config.bulk_buy_count,
        )
    return NormalStrategy(
        refresh_count=config.refresh_buy_count,
        bulk_count=config.bulk_buy_count,
    )


__all__ = [
    "Action",
    "ActionKind",
    "BuyStrategy",
    "HalfCoinStrategy",
    "KeyStrategy",
    "NormalStrategy",
    "TickState",
    "build_strategy",
]
