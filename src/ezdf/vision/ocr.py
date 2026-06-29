"""OCR engine wrapper — easyocr, lazy-loaded so importing this module is cheap."""

from __future__ import annotations

import logging
import threading
from typing import TYPE_CHECKING, Optional

import numpy as np

from ezdf.vision.normalize import parse_int

if TYPE_CHECKING:
    from PIL.Image import Image

log = logging.getLogger(__name__)


class OCREngine:
    """Lazy-loaded easyocr reader. Thread-safe initialization."""

    def __init__(self, languages: tuple[str, ...] = ("en",), use_gpu: bool = True) -> None:
        self._languages = list(languages)
        self._use_gpu = use_gpu
        self._reader = None
        self._lock = threading.Lock()

    def _ensure_loaded(self) -> None:
        if self._reader is not None:
            return
        with self._lock:
            if self._reader is not None:
                return
            log.info("loading easyocr (gpu=%s)...", self._use_gpu)
            import easyocr  # heavy; import only when first used

            self._reader = easyocr.Reader(self._languages, gpu=self._use_gpu)
            log.info("easyocr ready")

    def read_int(self, image: "Image") -> Optional[int]:
        """Return the last recognized integer in `image`, or None on failure."""
        self._ensure_loaded()
        try:
            results = self._reader.readtext(np.array(image))
        except Exception as e:
            log.warning("ocr readtext failed: %s", e)
            return None
        if not results:
            return None
        # easyocr returns [(bbox, text, confidence), ...] — the last token is
        # the right-most/lowest, which matches the original code's assumption.
        text = results[-1][1]
        return parse_int(text)
