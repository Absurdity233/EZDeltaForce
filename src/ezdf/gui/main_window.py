"""Main window — wires GUI inputs to MarketBot config and lifecycle."""

from __future__ import annotations

import logging

from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QSpinBox,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)

from ezdf.config import BotConfig, BotMode, ConfigStore
from ezdf.core import MarketBot
from ezdf.gui.widgets import PriceLineEdit
from ezdf.input.hotkeys import HotkeyManager
from ezdf.vision.ocr import OCREngine

log = logging.getLogger(__name__)


class _BotThread(QThread):
    def __init__(self, bot: MarketBot) -> None:
        super().__init__()
        self.bot = bot

    def run(self) -> None:
        self.bot.run_forever()


class MainWindow(QMainWindow):
    """Main UI. Loads config on open, saves on every change & on close."""

    request_start = Signal()
    request_stop = Signal()

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("EZDeltaForce")
        self.resize(420, 380)

        self.store = ConfigStore()
        self.config = self.store.load()
        self.ocr = OCREngine(use_gpu=True)
        self.bot = MarketBot(self.ocr)
        self.bot.update_config(self.config)

        self._build_ui()
        self._load_into_ui()
        self._wire_signals()

        self.hotkeys = HotkeyManager()
        self.hotkeys.set_handlers(
            on_start=lambda: self.request_start.emit(),
            on_stop=lambda: self.request_stop.emit(),
        )
        self.request_start.connect(self._on_start)
        self.request_stop.connect(self._on_stop)

        self.thread = _BotThread(self.bot)
        self.thread.start()

    # ---------- UI construction ----------
    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        form = QFormLayout()
        layout.addLayout(form)

        self.ideal_input = PriceLineEdit()
        self.max_input = PriceLineEdit()
        self.gap_spin = QSpinBox()
        self.gap_spin.setRange(30, 5000)
        self.gap_spin.setSingleStep(10)
        self.gap_spin.setSuffix(" ms")
        self.target_spin = QSpinBox()
        self.target_spin.setRange(1, 9999)

        self.mode_combo = QComboBox()
        self.mode_combo.addItem("Normal (子弹/物资)", BotMode.NORMAL)
        self.mode_combo.addItem("Key (钥匙卡)", BotMode.KEY)
        self.mode_combo.addItem("Half-coin (隐藏价格柱)", BotMode.HALF_COIN)

        self.convertible_cb = QCheckBox("可兑换商品")
        self.dryrun_cb = QCheckBox("Dry-run（只决策，不点击）")

        form.addRow("理想价格", self.ideal_input)
        form.addRow("最高价格", self.max_input)
        form.addRow("循环间隔", self.gap_spin)
        form.addRow("钥匙卡目标次数", self.target_spin)
        form.addRow("模式", self.mode_combo)
        form.addRow(self.convertible_cb)
        form.addRow(self.dryrun_cb)

        btn_row = QHBoxLayout()
        self.start_btn = QPushButton("启动 (F8)")
        self.stop_btn = QPushButton("停止 (F9)")
        btn_row.addWidget(self.start_btn)
        btn_row.addWidget(self.stop_btn)
        layout.addLayout(btn_row)

        layout.addWidget(QLabel(
            "用法：先在游戏商店将鼠标放在目标物品上，再按 F8 启动。\n"
            "F9 停止；窗口关闭即保存配置。"
        ))

        self.setStatusBar(QStatusBar())
        self.statusBar().showMessage("就绪")

    def _load_into_ui(self) -> None:
        c = self.config
        self.ideal_input.set_value(c.ideal_price)
        self.max_input.set_value(c.unacceptable_price)
        self.gap_spin.setValue(c.loop_gap_ms)
        self.target_spin.setValue(c.target_buy_count)
        idx = self.mode_combo.findData(c.mode)
        if idx >= 0:
            self.mode_combo.setCurrentIndex(idx)
        self.convertible_cb.setChecked(c.is_convertible)
        self.dryrun_cb.setChecked(c.dry_run)
        self._apply_mode_visibility()

    def _wire_signals(self) -> None:
        self.ideal_input.value_changed.connect(self._push_config)
        self.max_input.value_changed.connect(self._push_config)
        self.gap_spin.valueChanged.connect(self._push_config)
        self.target_spin.valueChanged.connect(self._push_config)
        self.mode_combo.currentIndexChanged.connect(self._on_mode_changed)
        self.convertible_cb.toggled.connect(self._push_config)
        self.dryrun_cb.toggled.connect(self._push_config)
        self.start_btn.clicked.connect(self._on_start)
        self.stop_btn.clicked.connect(self._on_stop)

    # ---------- handlers ----------
    def _on_mode_changed(self) -> None:
        self._apply_mode_visibility()
        self._push_config()

    def _apply_mode_visibility(self) -> None:
        is_key = self.mode_combo.currentData() is BotMode.KEY
        self.max_input.setEnabled(not is_key)
        self.target_spin.setEnabled(is_key)

    def _push_config(self) -> None:
        try:
            cfg = BotConfig(
                ideal_price=self.ideal_input.value(),
                unacceptable_price=self.max_input.value(),
                loop_gap_ms=self.gap_spin.value(),
                target_buy_count=self.target_spin.value(),
                is_convertible=self.convertible_cb.isChecked(),
                mode=self.mode_combo.currentData(),
                dry_run=self.dryrun_cb.isChecked(),
                layout=self.config.layout,
            )
        except ValueError as e:
            self.statusBar().showMessage(f"配置无效: {e}")
            return
        self.config = cfg
        self.bot.update_config(cfg)
        self.store.save(cfg)
        self.statusBar().showMessage("配置已保存")

    def _on_start(self) -> None:
        self.bot.record_mouse_position()
        self.bot.set_running(True)
        self.statusBar().showMessage("运行中")

    def _on_stop(self) -> None:
        self.bot.set_running(False)
        self.statusBar().showMessage("已停止")

    def closeEvent(self, event) -> None:
        self.store.save(self.config)
        self.bot.set_running(False)
        super().closeEvent(event)
