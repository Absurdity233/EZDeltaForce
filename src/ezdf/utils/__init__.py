"""Utilities — admin elevation and logging."""

from ezdf.utils.admin import elevate_and_exit, is_admin
from ezdf.utils.logging_setup import setup_logging

__all__ = ["elevate_and_exit", "is_admin", "setup_logging"]
