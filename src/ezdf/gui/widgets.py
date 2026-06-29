"""Custom widgets — price input with thousands separator."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtGui import QIntValidator
from PySide6.QtWidgets import QLineEdit


class PriceLineEdit(QLineEdit):
    """LineEdit that formats integer input with thousands separators.

    Emits `value_changed(int)` with the parsed integer (commas stripped).
    """

    value_changed = Signal(int)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setValidator(_AllowCommasValidator(self))
        self.textChanged.connect(self._on_text_changed)
        self._formatting = False

    def _on_text_changed(self, text: str) -> None:
        if self._formatting:
            return
        raw = text.replace(",", "")
        if not raw:
            self.value_changed.emit(0)
            return
        if not raw.isdigit():
            return
        formatted = f"{int(raw):,}"
        if formatted != text:
            cursor_pos = self.cursorPosition()
            self._formatting = True
            self.setText(formatted)
            new_pos = cursor_pos + (len(formatted) - len(text))
            self.setCursorPosition(max(0, min(len(formatted), new_pos)))
            self._formatting = False
        self.value_changed.emit(int(raw))

    def value(self) -> int:
        text = self.text().replace(",", "")
        return int(text) if text.isdigit() else 0

    def set_value(self, v: int) -> None:
        self.setText(f"{v:,}")


class _AllowCommasValidator(QIntValidator):
    def validate(self, text, pos):
        return super().validate(text.replace(",", ""), pos)
