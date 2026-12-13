from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import (
    QColor,
    QIcon,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QRadialGradient,
)
from PySide6.QtWidgets import (
    QColorDialog,
    QDialog,
    QFrame,
    QGraphicsDropShadowEffect,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from app_state import (
    AppState,
    COOL_PRESET,
    MAX_BORDER_WIDTH,
    MIN_BORDER_WIDTH,
    PEACH_PRESET,
    PURE_WHITE_PRESET,
    SOFT_PINK_PRESET,
    WARM_PRESET,
)
from color_mixer import apply_brightness, hex_to_rgb, mix_rgb


ACCENT = "#7B5CD6"
TEXT = "#1E1B3A"


def _effective_rgb(color: str, intensity: int) -> tuple[int, int, int]:
    return mix_rgb(
        hex_to_rgb(color),
        (255, 255, 255),
        1.0 - intensity / 100.0,
    )


def _gradient_icon() -> QIcon:
    pixmap = QPixmap(32, 32)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    gradient = QRadialGradient(QPointF(10.0, 10.0), 24.0)
    gradient.setColorAt(0.0, QColor("#FFD9E8"))
    gradient.setColorAt(0.55, QColor("#F56DA9"))
    gradient.setColorAt(1.0, QColor("#7B5CD6"))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(gradient)
    painter.drawEllipse(3, 3, 26, 26)
    painter.setBrush(QColor("#FFFFFF"))
    painter.drawEllipse(9, 9, 14, 14)
    painter.end()
    return QIcon(pixmap)


def _card_shadow() -> QGraphicsDropShadowEffect:
    shadow = QGraphicsDropShadowEffect()
    shadow.setBlurRadius(24)
    shadow.setOffset(0, 6)
    shadow.setColor(QColor(84, 67, 120, 28))
    return shadow


class ToggleSwitch(QWidget):
    toggled = Signal(bool)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._checked = False
        self.setFixedSize(44, 24)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setAccessibleName("Glow toggle")

    def isChecked(self) -> bool:
        return self._checked

    def setChecked(self, checked: bool) -> None:
        checked = bool(checked)
        if checked != self._checked:
            self._checked = checked
            self.toggled.emit(checked)
            self.update()

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.setChecked(not self._checked)
        super().mouseReleaseEvent(event)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(ACCENT if self._checked else "#D7D3DF"))
        radius = self.height() / 2.0
        painter.drawRoundedRect(self.rect(), radius, radius)

        knob_margin = 3
        knob_size = self.height() - 2 * knob_margin
        knob_x = (
            self.width() - knob_size - knob_margin
            if self._checked
            else knob_margin
        )
        painter.setBrush(QColor("#FFFFFF"))
        painter.drawEllipse(knob_x, knob_margin, knob_size, knob_size)
        painter.end()


class GradientPowerButton(QPushButton):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("powerButton")
        self.setFixedSize(90, 90)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setAccessibleName("Turn Glow on or off")
        self._active = False

    def setActive(self, active: bool) -> None:
        active = bool(active)
        if active != self._active:
            self._active = active
            self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        if self._active:
            halo = QRadialGradient(QPointF(45.0, 45.0), 45.0)
            halo.setColorAt(0.0, QColor(243, 91, 174, 115))
            halo.setColorAt(0.65, QColor(243, 91, 174, 48))
            halo.setColorAt(1.0, QColor(243, 91, 174, 0))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(halo)
            painter.drawEllipse(0, 0, 90, 90)

        gradient = QLinearGradient(18.0, 14.0, 72.0, 78.0)
        gradient.setColorAt(0.0, QColor("#FFD8E8"))
        gradient.setColorAt(0.55, QColor("#EBC7F5"))
        gradient.setColorAt(1.0, QColor("#C4B1F0"))
        painter.setBrush(gradient)
        painter.drawEllipse(14, 14, 62, 62)

        painter.setPen(QPen(QColor("#6F3BB8"), 3.5))
        painter.drawArc(31, 29, 28, 28, 42 * 16, 276 * 16)
        painter.drawLine(45, 25, 45, 48)
        painter.end()


class SunIcon(QWidget):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setFixedSize(18, 18)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(QColor("#E76FAF"), 1.5))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(5, 5, 8, 8)
        for x1, y1, x2, y2 in (
            (9, 1, 9, 3),
            (9, 15, 9, 17),
            (1, 9, 3, 9),
            (15, 9, 17, 9),
            (3, 3, 5, 5),
            (13, 13, 15, 15),
            (13, 5, 15, 3),
            (3, 15, 5, 13),
        ):
            painter.drawLine(x1, y1, x2, y2)
        painter.end()


class ColorSwatchButton(QPushButton):
    def __init__(self, color: str, parent=None) -> None:
        super().__init__(parent)
        self._color = QColor(color)
        self.setFixedSize(34, 34)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def setColor(self, color: str) -> None:
        self._color = QColor(color)
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(QColor("#D8D1E5"), 1))
        painter.setBrush(self._color)
        painter.drawRoundedRect(2, 2, 30, 30, 8, 8)
        painter.end()


class GradientBar(QWidget):
    def __init__(self, state: AppState, parent=None) -> None:
        super().__init__(parent)
        self.state = state
        self.setFixedHeight(28)
        self.state.changed.connect(self.update)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        gradient = QLinearGradient(0.0, 0.0, float(self.width()), 0.0)
        gradient.setColorAt(
            0.0,
            QColor(*_effective_rgb(
                self.state.color_a,
                self.state.color_a_intensity,
            )),
        )
        gradient.setColorAt(
            1.0,
            QColor(*_effective_rgb(
                self.state.color_b,
                self.state.color_b_intensity,
            )),
        )
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(gradient)
        painter.drawRoundedRect(self.rect(), 14, 14)
        painter.end()


class PreviewWidget(QWidget):
    def __init__(self, state: AppState, parent=None) -> None:
        super().__init__(parent)
        self.state = state
        self.setObjectName("previewPanel")
        self.setMinimumSize(320, 420)
        self.state.changed.connect(self.update)

    def _preview_rgb(self) -> tuple[int, int, int]:
        color_a = _effective_rgb(
            self.state.color_a,
            self.state.color_a_intensity,
        )
        color_b = _effective_rgb(
            self.state.color_b,
            self.state.color_b_intensity,
        )
        mixed = mix_rgb(color_a, color_b, self.state.mix)
        return apply_brightness(mixed, self.state.brightness)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#EEEAF8"))
        painter.drawRoundedRect(self.rect(), 18, 18)

        center_x = self.width() / 2.0
        laptop_width = min(float(self.width()) * 0.72, 340.0)
        laptop_height = laptop_width * 0.62
        laptop_x = center_x - laptop_width / 2.0
        laptop_y = (self.height() - laptop_height) / 2.0 - 8.0

        shadow = QRectF(
            laptop_x - 18,
            laptop_y + laptop_height + 28,
            laptop_width + 36,
            18,
        )
        painter.setBrush(QColor(76, 64, 106, 35))
        painter.drawEllipse(shadow)

        frame = QRectF(laptop_x, laptop_y, laptop_width, laptop_height)
        painter.setBrush(QColor("#C9C5D1"))
        painter.drawRoundedRect(frame, 14, 14)

        screen = frame.adjusted(8, 8, -8, -8)
        screen_gradient = QLinearGradient(
            screen.topLeft(),
            screen.bottomRight(),
        )
        screen_gradient.setColorAt(0.0, QColor("#54B8FF"))
        screen_gradient.setColorAt(0.55, QColor("#1676D2"))
        screen_gradient.setColorAt(1.0, QColor("#0B3F98"))
        painter.setBrush(screen_gradient)
        painter.drawRoundedRect(screen, 8, 8)

        painter.setBrush(QColor(255, 255, 255, 38))
        painter.drawEllipse(
            screen.left() + screen.width() * 0.18,
            screen.top() + screen.height() * 0.15,
            screen.width() * 0.44,
            screen.height() * 0.40,
        )
        painter.setBrush(QColor(34, 91, 194, 80))
        painter.drawEllipse(
            screen.left() + screen.width() * 0.50,
            screen.top() + screen.height() * 0.33,
            screen.width() * 0.34,
            screen.height() * 0.42,
        )

        ring = QPainterPath()
        ring.addRoundedRect(frame.adjusted(-5, -5, 5, 5), 18, 18)
        ring.addRoundedRect(frame.adjusted(8, 8, -8, -8), 10, 10)
        ring.setFillRule(Qt.FillRule.OddEvenFill)
        ring_gradient = QLinearGradient(
            frame.topLeft(),
            frame.bottomRight(),
        )
        brightness = self.state.brightness
        color_a = QColor(*apply_brightness(
            _effective_rgb(
                self.state.color_a,
                self.state.color_a_intensity,
            ),
            brightness,
        ))
        color_b = QColor(*apply_brightness(
            _effective_rgb(
                self.state.color_b,
                self.state.color_b_intensity,
            ),
            brightness,
        ))
        core = QColor(*self._preview_rgb())
        if not self.state.enabled:
            color_a.setAlpha(0)
            color_b.setAlpha(0)
            core.setAlpha(0)
        ring_gradient.setColorAt(0.0, color_a)
        ring_gradient.setColorAt(0.5, core)
        ring_gradient.setColorAt(1.0, color_b)
        painter.setBrush(ring_gradient)
        painter.drawPath(ring)

        base = QRectF(
            laptop_x - 20,
            laptop_y + laptop_height + 2,
            laptop_width + 40,
            12,
        )
        painter.setBrush(QColor("#B9B5C1"))
        painter.drawRoundedRect(base, 6, 6)
        painter.end()


class CardFrame(QFrame):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("card")
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setGraphicsEffect(_card_shadow())


def _slider(name: str, maximum: int) -> QSlider:
    slider = QSlider(Qt.Orientation.Horizontal)
    slider.setObjectName(name)
    slider.setRange(0, maximum)
    return slider


def _label(text: str, object_name: str = "") -> QLabel:
    label = QLabel(text)
    if object_name:
        label.setObjectName(object_name)
    return label


class SettingsWindow(QDialog):
    def __init__(self, state: AppState) -> None:
        super().__init__()
        self.state = state
        self.setObjectName("settingsWindow")
        self.setWindowTitle("Glow")
        self.setWindowIcon(_gradient_icon())
        self.setWindowFlags(
            Qt.WindowType.Window
            | Qt.WindowType.WindowMinimizeButtonHint
            | Qt.WindowType.WindowMaximizeButtonHint
            | Qt.WindowType.WindowCloseButtonHint
        )
        self.setMinimumSize(860, 620)

        root = QVBoxLayout(self)
        root.setContentsMargins(26, 22, 26, 26)
        root.setSpacing(18)

        content = QGridLayout()
        content.setContentsMargins(0, 0, 0, 0)
        content.setHorizontalSpacing(22)
        content.setColumnStretch(0, 3)
        content.setColumnStretch(1, 2)

        left = QVBoxLayout()
        left.setSpacing(16)
        left.addLayout(self._build_header())
        left.addWidget(self._build_brightness_card())
        left.addWidget(self._build_color_card())
        left.addWidget(self._build_width_card())
        left.addStretch()

        preview = PreviewWidget(state)
        preview.setGraphicsEffect(_card_shadow())
        content.addLayout(left, 0, 0)
        content.addWidget(preview, 0, 1)
        root.addLayout(content)

        self.state.changed.connect(self._sync_from_state)
        self._sync_from_state()

    def _build_header(self) -> QHBoxLayout:
        header = QHBoxLayout()
        header.setContentsMargins(4, 0, 4, 0)

        self.power_button = GradientPowerButton()
        self.power_button.clicked.connect(
            lambda: self.state.set_enabled(not self.state.enabled)
        )

        title = QLabel("Glow")
        title.setObjectName("windowTitle")

        header.addWidget(self.power_button)
        header.addWidget(title)
        header.addStretch()

        self.toggle = ToggleSwitch()
        self.toggle.toggled.connect(self.state.set_enabled)
        header.addWidget(self.toggle)
        return header

    def _build_brightness_card(self) -> CardFrame:
        card = CardFrame()
        layout = QHBoxLayout(card)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(14)

        self.brightness_slider = _slider("brightnessSlider", 100)
        self.brightness_label = _label("75%", "valueLabel")
        self.brightness_slider.valueChanged.connect(
            self.state.set_brightness
        )

        layout.addWidget(SunIcon())
        layout.addWidget(self.brightness_slider, 1)
        layout.addWidget(self.brightness_label)
        return card

    def _build_color_card(self) -> CardFrame:
        card = CardFrame()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        self.color_a_swatch = ColorSwatchButton(self.state.color_a)
        self.color_a_swatch.clicked.connect(
            lambda: self._choose_color("color_a")
        )
        self.color_a_slider = _slider("colorASlider", 100)
        self.color_a_slider.valueChanged.connect(
            self.state.set_color_a_intensity
        )
        self.color_a_label = _label("70%", "valueLabel")

        row_a = QHBoxLayout()
        row_a.setSpacing(12)
        row_a.addWidget(self.color_a_swatch)
        row_a.addWidget(self.color_a_slider, 1)
        row_a.addWidget(self.color_a_label)

        self.color_b_swatch = ColorSwatchButton(self.state.color_b)
        self.color_b_swatch.clicked.connect(
            lambda: self._choose_color("color_b")
        )
        self.color_b_slider = _slider("colorBSlider", 100)
        self.color_b_slider.valueChanged.connect(
            self.state.set_color_b_intensity
        )
        self.color_b_label = _label("33%", "valueLabel")

        row_b = QHBoxLayout()
        row_b.setSpacing(12)
        row_b.addWidget(self.color_b_swatch)
        row_b.addWidget(self.color_b_slider, 1)
        row_b.addWidget(self.color_b_label)

        self.gradient_bar = GradientBar(self.state)
        self.blend_slider = _slider("blendSlider", 100)
        self.blend_slider.valueChanged.connect(
            lambda value: self.state.set_mix(value / 100.0)
        )
        self.blend_label = _label("50%", "valueLabel")

        blend_row = QHBoxLayout()
        blend_row.addWidget(_label("Blend"))
        blend_row.addWidget(self.blend_slider, 1)
        blend_row.addWidget(self.blend_label)

        presets = QHBoxLayout()
        presets.setSpacing(8)
        warm = QPushButton("Warm")
        warm.setObjectName("presetButton")
        warm.clicked.connect(lambda: self.state.apply_preset(WARM_PRESET))
        cool = QPushButton("Cool")
        cool.setObjectName("presetButton")
        cool.clicked.connect(lambda: self.state.apply_preset(COOL_PRESET))
        pink = QPushButton("Soft pink")
        pink.setObjectName("presetButton")
        pink.clicked.connect(
            lambda: self.state.apply_preset(SOFT_PINK_PRESET)
        )
        peach = QPushButton("Peach")
        peach.setObjectName("presetButton")
        peach.clicked.connect(lambda: self.state.apply_preset(PEACH_PRESET))
        white = QPushButton("Pure white")
        white.setObjectName("presetButton")
        white.clicked.connect(
            lambda: self.state.apply_preset(PURE_WHITE_PRESET)
        )
        presets.addWidget(warm)
        presets.addWidget(cool)
        presets.addWidget(pink)
        presets.addWidget(peach)
        presets.addWidget(white)
        presets.addStretch()

        layout.addLayout(row_a)
        layout.addLayout(row_b)
        layout.addWidget(self.gradient_bar)
        layout.addLayout(blend_row)
        layout.addLayout(presets)
        return card

    def _build_width_card(self) -> CardFrame:
        card = CardFrame()
        layout = QHBoxLayout(card)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(14)

        self.width_slider = _slider("widthSlider", MAX_BORDER_WIDTH)
        self.width_slider.setMinimum(MIN_BORDER_WIDTH)
        self.width_slider.valueChanged.connect(
            self.state.set_border_width
        )
        self.width_label = _label("72 px", "valueLabel")

        layout.addWidget(_label("Border"))
        layout.addWidget(self.width_slider, 1)
        layout.addWidget(self.width_label)
        return card

    def _choose_color(self, target: str) -> None:
        current = (
            self.state.color_a
            if target == "color_a"
            else self.state.color_b
        )
        color = QColorDialog.getColor(
            QColor(current),
            self,
            "Choose Glow color",
        )
        if not color.isValid():
            return

        normalized = color.name().upper()
        if target == "color_a":
            self.state.set_color_a(normalized)
        else:
            self.state.set_color_b(normalized)

    def _sync_from_state(self) -> None:
        sliders = (
            self.brightness_slider,
            self.color_a_slider,
            self.color_b_slider,
            self.blend_slider,
            self.width_slider,
        )
        for slider in sliders:
            slider.blockSignals(True)

        self.toggle.blockSignals(True)
        self.toggle.setChecked(self.state.enabled)
        self.toggle.blockSignals(False)
        self.power_button.setActive(self.state.enabled)

        self.brightness_slider.setValue(self.state.brightness)
        self.brightness_label.setText(f"{self.state.brightness}%")
        self.color_a_slider.setValue(self.state.color_a_intensity)
        self.color_a_label.setText(f"{self.state.color_a_intensity}%")
        self.color_b_slider.setValue(self.state.color_b_intensity)
        self.color_b_label.setText(f"{self.state.color_b_intensity}%")
        self.blend_slider.setValue(round(self.state.mix * 100))
        self.blend_label.setText(f"{round(self.state.mix * 100)}%")
        self.width_slider.setValue(self.state.border_width)
        self.width_label.setText(f"{self.state.border_width} px")
        self.color_a_swatch.setColor(self.state.color_a)
        self.color_b_swatch.setColor(self.state.color_b)

        for slider in sliders:
            slider.blockSignals(False)
