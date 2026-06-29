"""Mouse actions — normalized coordinates in, pixel actions out."""

from __future__ import annotations

import pyautogui

from ezdf.config.models import Point
from ezdf.vision.capture import to_pixel_point


def move_to(point: Point) -> None:
    x, y = to_pixel_point(point)
    pyautogui.moveTo(x, y)


def click_at(point: Point, clicks: int = 1) -> None:
    x, y = to_pixel_point(point)
    pyautogui.click(x=x, y=y, clicks=clicks)


def click_pixel(x: int, y: int, clicks: int = 1) -> None:
    pyautogui.click(x=x, y=y, clicks=clicks)


def get_position_pixel() -> tuple[int, int]:
    pos = pyautogui.position()
    return int(pos[0]), int(pos[1])


def press_key(key: str) -> None:
    pyautogui.press(key)
