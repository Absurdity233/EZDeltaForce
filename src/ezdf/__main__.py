"""Entry point — `python -m ezdf`."""

from __future__ import annotations

import logging
import sys

from ezdf.utils import elevate_and_exit, is_admin, setup_logging

log = logging.getLogger(__name__)


def main() -> int:
    if not is_admin():
        elevate_and_exit()  # exits

    setup_logging()
    log.info("正在初始化")

    # Import Qt only after admin check so the UAC re-launch is cheap.
    from PySide6.QtWidgets import QApplication

    from ezdf.gui import MainWindow

    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
