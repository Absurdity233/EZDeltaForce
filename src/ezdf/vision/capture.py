"""Screen capture using pyautogui — converts normalized Rects to pixels."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import pyautogui

from ezdf.config.models import Point, Rect

if TYPE_CHECKING:
    from PIL.Image import Image


def _screen_size() -> tuple[int, int]:
    size = pyautogui.size()
    return int(size.width), int(size.height)


def to_pixel_rect(rect: Rect) -> tuple[int, int, int, int]:
    w, h = _screen_size()
    return (
        int(rect.left * w),
        int(rect.top * h),
        int(rect.right * w),
        int(rect.bottom * h),
    )


def to_pixel_point(point: Point) -> tuple[int, int]:
    w, h = _screen_size()
    return int(point.x * w), int(point.y * h)


def capture_region(rect: Rect, debug_path: Path | None = None) -> "Image":
    left, top, right, bottom = to_pixel_rect(rect)
    img = pyautogui.screenshot(region=(left, top, right - left, bottom - top))
    if debug_path is not None:
        debug_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(debug_path)
    return img
