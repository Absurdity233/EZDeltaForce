"""Pure unit tests for purchase strategies — no mocks needed."""

from __future__ import annotations

import pytest

from ezdf.strategies import (
    ActionKind,
    HalfCoinStrategy,
    KeyStrategy,
    NormalStrategy,
    TickState,
)


def _state(price: int, ideal: int = 1000, max_: int = 2000, remaining: int = 5) -> TickState:
    return TickState(
        lowest_price=price,
        ideal_price=ideal,
        unacceptable_price=max_,
        is_first_loop=False,
        remaining_buys=remaining,
    )


class TestNormalStrategy:
    def setup_method(self) -> None:
        self.s = NormalStrategy(refresh_count=31, bulk_count=200)

    def test_above_unacceptable_triggers_free_refresh(self):
        action = self.s.decide(_state(price=2500, ideal=1000, max_=2000))
        assert action.kind is ActionKind.FREE_REFRESH

    def test_above_ideal_triggers_paid_refresh(self):
        action = self.s.decide(_state(price=1500, ideal=1000, max_=2000))
        assert action.kind is ActionKind.REFRESH
        assert action.count == 31

    def test_at_or_below_ideal_buys_bulk(self):
        action = self.s.decide(_state(price=1000, ideal=1000, max_=2000))
        assert action.kind is ActionKind.BUY
        assert action.count == 200

    def test_boundary_at_unacceptable_paid_refresh_not_free(self):
        action = self.s.decide(_state(price=2000, ideal=1000, max_=2000))
        assert action.kind is ActionKind.REFRESH

    def test_custom_counts_propagate(self):
        s = NormalStrategy(refresh_count=10, bulk_count=50)
        assert s.decide(_state(price=1500)).count == 10
        assert s.decide(_state(price=500)).count == 50


class TestKeyStrategy:
    def setup_method(self) -> None:
        self.s = KeyStrategy()

    def test_remaining_zero_stops(self):
        action = self.s.decide(_state(price=500, ideal=1000, remaining=0))
        assert action.kind is ActionKind.STOP

    def test_above_ideal_free_refresh(self):
        action = self.s.decide(_state(price=1500, ideal=1000, remaining=3))
        assert action.kind is ActionKind.FREE_REFRESH

    def test_below_ideal_buys_one(self):
        action = self.s.decide(_state(price=500, ideal=1000, remaining=3))
        assert action.kind is ActionKind.BUY
        assert action.count == 1

    def test_does_not_need_unacceptable_price(self):
        assert self.s.needs_unacceptable_price is False


class TestHalfCoinStrategy:
    """HalfCoin shares decisions with Normal; the difference is the executor's
    price source. We verify behavioral parity here."""

    def test_matches_normal_decisions(self):
        normal = NormalStrategy(refresh_count=31, bulk_count=200)
        half = HalfCoinStrategy(refresh_count=31, bulk_count=200)
        for price in (100, 999, 1000, 1001, 1999, 2000, 2001, 5000):
            s = _state(price=price, ideal=1000, max_=2000)
            assert normal.decide(s).kind is half.decide(s).kind


@pytest.mark.parametrize(
    ("price", "ideal", "max_", "expected"),
    [
        (0, 1000, 2000, ActionKind.BUY),
        (1, 1000, 2000, ActionKind.BUY),
        (1000, 1000, 2000, ActionKind.BUY),
        (1001, 1000, 2000, ActionKind.REFRESH),
        (2000, 1000, 2000, ActionKind.REFRESH),
        (2001, 1000, 2000, ActionKind.FREE_REFRESH),
    ],
)
def test_normal_boundary_table(price, ideal, max_, expected):
    s = NormalStrategy()
    action = s.decide(_state(price=price, ideal=ideal, max_=max_))
    assert action.kind is expected
