from __future__ import annotations
from typing import Callable, List, Optional
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtWidgets import QWidget, QLabel, QVBoxLayout
from PyQt5.QtGui import QFont, QPalette, QColor
from .lyrics import LrcLine


class LyricsOverlay(QWidget):
    def __init__(self, opacity: float = 0.7, font_point_size: int = 24) -> None:
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowOpacity(max(0.1, min(opacity, 1.0)))

        layout = QVBoxLayout()
        self.label = QLabel("Paste a YouTube URL via CLI to start")
        self.label.setAlignment(Qt.AlignCenter)
        font = QFont()
        font.setPointSize(font_point_size)
        self.label.setFont(font)
        # Use outline-like effect by shadow via stylesheet for readability
        self.label.setStyleSheet(
            "color: white;"
        )

        layout.addWidget(self.label)
        layout.setContentsMargins(20, 20, 20, 20)
        self.setLayout(layout)

        self.timer = QTimer(self)
        self.timer.setInterval(33)
        self.timer.timeout.connect(self._tick)
        self.time_source: Optional[Callable[[], float]] = None

        self._lrc: List[LrcLine] = []
        self._plain_text: Optional[str] = None
        self._current_index: int = -1

        self.resize(800, 200)

    def load_lrc(self, lrc: List[LrcLine]) -> None:
        self._lrc = lrc
        self._plain_text = None
        self._current_index = -1
        self.timer.start()

    def load_plain_text(self, text: str) -> None:
        self._plain_text = text
        self._lrc = []
        self._current_index = -1
        self.label.setText(text)
        self.timer.stop()

    def bind_time_source(self, fn: Callable[[], float]) -> None:
        self.time_source = fn
        if self._lrc:
            self.timer.start()

    def mousePressEvent(self, event):  # type: ignore[override]
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):  # type: ignore[override]
        if event.buttons() & Qt.LeftButton:
            self.move(event.globalPos() - self._drag_pos)
            event.accept()

    def _tick(self) -> None:
        if not self.time_source or not self._lrc:
            return
        t = self.time_source()
        # Find current line based on time
        while self._current_index + 1 < len(self._lrc) and self._lrc[self._current_index + 1].time_seconds <= t:
            self._current_index += 1
        idx = max(0, self._current_index)
        if 0 <= idx < len(self._lrc):
            self.label.setText(self._lrc[idx].text)
