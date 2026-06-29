"""Text-to-int normalization used by OCR results.

Extracted into its own module so we can unit-test without loading easyocr.
"""

from __future__ import annotations

from typing import Optional


_REPLACEMENTS = {",": "", ".": "", " ": "", "g": "9", "G": "9", "O": "0", "o": "0"}


def parse_int(text: Optional[str]) -> Optional[int]:
    """Parse a noisy OCR string into an int, returning None on failure.

    Common substitutions: g/G → 9, O/o → 0; strips thousands separators and
    decimals (game prices are integer credits).
    """
    if not text:
        return None
    cleaned = text
    for src, dst in _REPLACEMENTS.items():
        cleaned = cleaned.replace(src, dst)
    if not cleaned.isdigit():
        return None
    try:
        return int(cleaned)
    except ValueError:
        return None
