from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QGuiApplication, QPainter
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QSlider,
)

from app_state import AppState
from overlay import TOP_MARGIN
from settings_window import SunIcon, ToggleSwitch


class FloatingControls(QFrame):
    closed = Signal()
    settings_requested = Signal()

    def __init__(self, state: AppState) -> None:
        super().__init__()
        self.state = state

        self.setObjectName("floatingControls")
        self.setWindowTitle("Glow")
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setFixedSize(260, 44)
        self.setFrameShape(QFrame.Shape.NoFrame)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 0, 12, 0)
        layout.setSpacing(5)

        title = QLabel("Glow")
        title.setObjectName("miniTitle")

        self.brightness_slider = QSlider(Qt.Orientation.Horizontal)
        self.brightness_slider.setObjectName("miniBrightnessSlider")
        self.brightness_slider.setRange(0, 100)
        self.brightness_slider.setFixedWidth(72)

        self.toggle = ToggleSwitch()
        self.toggle.setFixedSize(36, 20)

        self.settings_button = QPushButton("⚙")
        self.settings_button.setObjectName("miniSettingsButton")
        self.settings_button.setFixedSize(24, 24)
        self.settings_button.setCursor(Qt.CursorShape.PointingHandCursor)

        self.close_button = QPushButton("×")
        self.close_button.setObjectName("miniCloseButton")
        self.close_button.setFixedSize(24, 24)
        self.close_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.close_button.setAccessibleName("Close Glow")

        layout.addWidget(title)
        layout.addWidget(SunIcon())
        layout.addWidget(self.brightness_slider)
        layout.addWidget(self.toggle)
        layout.addWidget(self.settings_button)
        layout.addWidget(self.close_button)

        self.toggle.toggled.connect(self.state.set_enabled)
        self.brightness_slider.valueChanged.connect(
            self.state.set_brightness
        )
        self.settings_button.clicked.connect(
            self.settings_requested.emit
        )
        self.close_button.clicked.connect(self.close)
        self.state.changed.connect(self._sync_from_state)
        self._sync_from_state()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(65, 55, 85, 26))
        painter.drawRoundedRect(
            self.rect().adjusted(2, 4, -2, 2),
            22,
            22,
        )

        painter.setPen(QColor(255, 255, 255, 150))
        painter.setBrush(QColor(245, 240, 252, 200))
        painter.drawRoundedRect(
            self.rect().adjusted(0, 0, -1, -1),
            22,
            22,
        )
        painter.end()

    def _sync_from_state(self) -> None:
        self.toggle.blockSignals(True)
        self.brightness_slider.blockSignals(True)
        self.toggle.setChecked(self.state.enabled)
        self.brightness_slider.setValue(self.state.brightness)
        self.brightness_slider.blockSignals(False)
        self.toggle.blockSignals(False)
        self._reposition()

    def showEvent(self, event) -> None:
        self._reposition()
        super().showEvent(event)

    def _reposition(self) -> None:
        screen = QGuiApplication.primaryScreen()
        if screen is None:
            return

        geometry = screen.availableGeometry()
        margin = 24
        x = geometry.right() - self.width() - margin
        y = (
            geometry.top()
            + TOP_MARGIN
            + self.state.border_width
            + 40
        )
        y = min(y, geometry.bottom() - self.height())
        self.move(x, y)

    def closeEvent(self, event) -> None:
        self.closed.emit()
        super().closeEvent(event)
