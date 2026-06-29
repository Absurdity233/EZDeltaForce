"""Normal mode: buy big when cheap, refresh when above ideal, free-refresh when too expensive."""

from __future__ import annotations

from ezdf.strategies.base import Action, ActionKind, BuyStrategy, TickState


class NormalStrategy(BuyStrategy):
    def __init__(self, refresh_count: int = 31, bulk_count: int = 200) -> None:
        self.refresh_count = refresh_count
        self.bulk_count = bulk_count

    @property
    def needs_unacceptable_price(self) -> bool:
        return True

    def decide(self, state: TickState) -> Action:
        if state.lowest_price > state.unacceptable_price:
            return Action(
                ActionKind.FREE_REFRESH,
                reason=f"price {state.lowest_price} > max {state.unacceptable_price}",
            )
        if state.lowest_price > state.ideal_price:
            return Action(
                ActionKind.REFRESH,
                count=self.refresh_count,
                reason=f"price {state.lowest_price} > ideal {state.ideal_price}",
            )
        return Action(
            ActionKind.BUY,
            count=self.bulk_count,
            reason=f"price {state.lowest_price} <= ideal {state.ideal_price}",
        )
