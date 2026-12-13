from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import (
    QColor,
    QCursor,
    QGuiApplication,
    QLinearGradient,
    QPainter,
    QPainterPath,
)
from PySide6.QtWidgets import QWidget

from app_state import AppState
from color_mixer import apply_brightness, hex_to_rgb, mix_rgb


HOVER_CLEAR_LENGTH = 240
CURSOR_POLL_INTERVAL_MS = 16
OVERLAY_MARGIN = 8
TOP_MARGIN = 50
OUTER_RADIUS_RATIO = 0.12


class GlowOverlay(QWidget):
    def __init__(self, state: AppState) -> None:
        super().__init__()
        self.state = state

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.WindowTransparentForInput
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

        screen = QGuiApplication.primaryScreen()
        if screen is None:
            raise RuntimeError("No screen is available.")
        available = screen.availableGeometry()
        self.setGeometry(
            available.adjusted(
                OVERLAY_MARGIN,
                TOP_MARGIN,
                -OVERLAY_MARGIN,
                -OVERLAY_MARGIN,
            )
        )

        self._hover_pos: QPointF | None = None
        self._cursor_timer = QTimer(self)
        self._cursor_timer.timeout.connect(self._update_cursor_hover)
        self._cursor_timer.start(CURSOR_POLL_INTERVAL_MS)

        self.state.changed.connect(self._on_state_changed)
        self._on_state_changed()

    def _on_state_changed(self) -> None:
        self.setVisible(self.state.enabled)
        if not self.state.enabled:
            self._hover_pos = None
        self.update()

    def _ring_path(self) -> QPainterPath:
        outer = QRectF(
            0.0,
            0.0,
            float(self.width()),
            float(self.height()),
        )
        available = min(self.width(), self.height()) // 2
        border = min(self.state.border_width, available)
        outer_radius = min(self.width(), self.height()) * OUTER_RADIUS_RATIO
        inner_radius = max(0.0, outer_radius - border * 0.2)
        inner = QRectF(
            float(border),
            float(border),
            float(self.width() - 2 * border),
            float(self.height() - 2 * border),
        )

        path = QPainterPath()
        path.addRoundedRect(outer, outer_radius, outer_radius)
        path.addRoundedRect(inner, inner_radius, inner_radius)
        path.setFillRule(Qt.FillRule.OddEvenFill)
        return path

    def _update_cursor_hover(self) -> None:
        if not self.state.enabled:
            return

        local_pos = self.mapFromGlobal(QCursor.pos())
        point = QPointF(local_pos)
        ring_path = self._ring_path()
        next_hover = point if ring_path.contains(point) else None

        if next_hover != self._hover_pos:
            self._hover_pos = next_hover
            self.update()

    def _hover_clear_rect(self) -> QRectF | None:
        if self._hover_pos is None:
            return None

        border = min(
            self.state.border_width,
            min(self.width(), self.height()) // 2,
        )
        point = self._hover_pos
        edge_distances = {
            "top": point.y(),
            "bottom": float(self.height()) - point.y(),
            "left": point.x(),
            "right": float(self.width()) - point.x(),
        }
        nearest_edge = min(edge_distances, key=edge_distances.get)

        if nearest_edge in ("top", "bottom"):
            x = max(
                0.0,
                min(
                    float(self.width()) - HOVER_CLEAR_LENGTH,
                    point.x() - HOVER_CLEAR_LENGTH / 2.0,
                ),
            )
            y = 0.0 if nearest_edge == "top" else float(self.height() - border)
            return QRectF(x, y, float(HOVER_CLEAR_LENGTH), float(border))

        y = max(
            0.0,
            min(
                float(self.height()) - HOVER_CLEAR_LENGTH,
                point.y() - HOVER_CLEAR_LENGTH / 2.0,
            ),
        )
        x = 0.0 if nearest_edge == "left" else float(self.width() - border)
        return QRectF(x, y, float(border), float(HOVER_CLEAR_LENGTH))

    def _draw_soft_band(self, painter: QPainter) -> None:
        width = float(self.width())
        height = float(self.height())
        border = float(min(self.state.border_width, min(self.width(), self.height()) // 2))
        color_a = mix_rgb(
            hex_to_rgb(self.state.color_a),
            (255, 255, 255),
            1.0 - self.state.color_a_intensity / 100.0,
        )
        color_b = mix_rgb(
            hex_to_rgb(self.state.color_b),
            (255, 255, 255),
            1.0 - self.state.color_b_intensity / 100.0,
        )
        mixed = mix_rgb(color_a, color_b, self.state.mix)
        core = mix_rgb(mixed, (255, 255, 255), 0.35)
        outer_a = QColor(
            *apply_brightness(color_a, self.state.brightness)
        )
        inner_b = QColor(
            *apply_brightness(color_b, self.state.brightness)
        )
        core_color = QColor(
            *apply_brightness(core, self.state.brightness)
        )

        painter.setClipPath(self._ring_path())

        top_gradient = QLinearGradient(0.0, 0.0, 0.0, border)
        top_gradient.setColorAt(0.0, outer_a)
        top_gradient.setColorAt(0.5, core_color)
        top_gradient.setColorAt(1.0, inner_b)
        painter.fillRect(QRectF(0.0, 0.0, width, border), top_gradient)

        bottom_gradient = QLinearGradient(0.0, height, 0.0, height - border)
        bottom_gradient.setColorAt(0.0, outer_a)
        bottom_gradient.setColorAt(0.5, core_color)
        bottom_gradient.setColorAt(1.0, inner_b)
        painter.fillRect(
            QRectF(0.0, height - border, width, border),
            bottom_gradient,
        )

        left_gradient = QLinearGradient(0.0, 0.0, border, 0.0)
        left_gradient.setColorAt(0.0, outer_a)
        left_gradient.setColorAt(0.5, core_color)
        left_gradient.setColorAt(1.0, inner_b)
        painter.fillRect(QRectF(0.0, 0.0, border, height), left_gradient)

        right_gradient = QLinearGradient(width, 0.0, width - border, 0.0)
        right_gradient.setColorAt(0.0, outer_a)
        right_gradient.setColorAt(0.5, core_color)
        right_gradient.setColorAt(1.0, inner_b)
        painter.fillRect(
            QRectF(width - border, 0.0, border, height),
            right_gradient,
        )

    def paintEvent(self, event) -> None:
        if not self.state.enabled:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        self._draw_soft_band(painter)

        hover_clear_rect = self._hover_clear_rect()
        if hover_clear_rect is not None:
            painter.setClipping(False)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(Qt.BrushStyle.SolidPattern)
            painter.setCompositionMode(
                QPainter.CompositionMode.CompositionMode_Clear
            )
            painter.drawRect(hover_clear_rect)

        painter.end()

