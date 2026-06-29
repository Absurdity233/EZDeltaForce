"""Admin/UAC helpers (Windows)."""

from __future__ import annotations

import ctypes
import sys


def is_admin() -> bool:
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except (AttributeError, OSError):
        return False


def elevate_and_exit() -> None:
    """Re-launch the current process with UAC elevation, then exit.

    No-op on non-Windows.
    """
    if not hasattr(ctypes, "windll"):
        return
    ctypes.windll.shell32.ShellExecuteW(
        None, "runas", sys.executable, " ".join(sys.argv), None, 1
    )
    sys.exit(0)
