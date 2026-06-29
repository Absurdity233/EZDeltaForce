"""Key-card mode: buy 1 at a time, free-refresh when above ideal, stop after N buys."""

from __future__ import annotations

from ezdf.strategies.base import Action, ActionKind, BuyStrategy, TickState


class KeyStrategy(BuyStrategy):
    @property
    def needs_unacceptable_price(self) -> bool:
        return False

    def decide(self, state: TickState) -> Action:
        if state.remaining_buys <= 0:
            return Action(ActionKind.STOP, reason="target reached")
        if state.lowest_price > state.ideal_price:
            return Action(
                ActionKind.FREE_REFRESH,
                reason=f"price {state.lowest_price} > ideal {state.ideal_price}",
            )
        return Action(
            ActionKind.BUY,
            count=1,
            reason=(
                f"price {state.lowest_price} <= ideal {state.ideal_price}, "
                f"remaining {state.remaining_buys}"
            ),
        )
