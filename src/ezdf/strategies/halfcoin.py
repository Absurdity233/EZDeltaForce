"""Half-coin mode: identical decisions to Normal, but the executor sources
`lowest_price` from the Half-coin balance delta rather than the on-screen
price tag. The strategy itself is the same as Normal — only the executor
differs. We subclass Normal so any decision tweaks stay in lockstep.
"""

from __future__ import annotations

from ezdf.strategies.normal import NormalStrategy


class HalfCoinStrategy(NormalStrategy):
    """Reuses Normal's decision logic; flagged so the executor knows to use
    the balance-delta price source instead of OCR."""
