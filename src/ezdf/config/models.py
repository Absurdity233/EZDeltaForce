"""Pydantic config models for the bot.

All coordinates are stored as normalized [0, 1] ratios so the same profile
works across resolutions. Pixel conversion happens in the vision/input layers.
"""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field, field_validator


class BotMode(str, Enum):
    NORMAL = "normal"
    KEY = "key"
    HALF_COIN = "half_coin"


class Rect(BaseModel):
    """Normalized rectangle [left, top, right, bottom] in [0, 1]."""

    left: float = Field(ge=0.0, le=1.0)
    top: float = Field(ge=0.0, le=1.0)
    right: float = Field(ge=0.0, le=1.0)
    bottom: float = Field(ge=0.0, le=1.0)

    def as_tuple(self) -> tuple[float, float, float, float]:
        return (self.left, self.top, self.right, self.bottom)


class Point(BaseModel):
    """Normalized point [x, y] in [0, 1]."""

    x: float = Field(ge=0.0, le=1.0)
    y: float = Field(ge=0.0, le=1.0)

    def as_tuple(self) -> tuple[float, float]:
        return (self.x, self.y)


class LayoutProfile(BaseModel):
    """Screen-coordinate profile. Default values target 2560x1440."""

    name: str = "default-2560x1440"
    price_rect_convertible: Rect = Rect(
        left=2179 / 2560, top=1078 / 1440, right=2308 / 2560, bottom=1102 / 1440
    )
    price_rect_nonconvertible: Rect = Rect(
        left=2179 / 2560, top=1156 / 1440, right=2308 / 2560, bottom=1178 / 1440
    )
    quantity_slider_min: Point = Point(x=2028 / 2560, y=1112 / 1440)
    quantity_slider_max: Point = Point(x=2324 / 2560, y=1112 / 1440)
    buy_button: Point = Point(x=2186 / 2560, y=1225 / 1440)
    convertible_y_offset: float = (1038 - 1112) / 1440
    balance_anchor: Point = Point(x=2200 / 2560, y=70 / 1440)
    balance_half_coin_rect: Rect = Rect(
        left=1930 / 2560, top=363 / 1440, right=2324 / 2560, bottom=387 / 1440
    )


class BotConfig(BaseModel):
    """Top-level bot configuration."""

    ideal_price: int = Field(default=0, ge=0)
    unacceptable_price: int = Field(default=0, ge=0)
    loop_gap_ms: int = Field(default=150, ge=30, le=5000)
    target_buy_count: int = Field(default=1, ge=1)
    is_convertible: bool = True
    mode: BotMode = BotMode.NORMAL
    dry_run: bool = False

    refresh_buy_count: int = Field(default=31, ge=1, le=200)
    bulk_buy_count: int = Field(default=200, ge=1, le=200)

    layout: LayoutProfile = LayoutProfile()

    @field_validator("unacceptable_price")
    @classmethod
    def _check_unacceptable_ge_ideal(cls, v: int, info) -> int:
        ideal = info.data.get("ideal_price", 0)
        if v != 0 and v < ideal:
            raise ValueError("unacceptable_price must be >= ideal_price (or 0)")
        return v
