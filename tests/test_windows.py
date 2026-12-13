import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import Qt
from PySide6.QtCore import QPointF
from PySide6.QtGui import QImage
from PySide6.QtWidgets import QApplication

from app_state import AppState
from floating_controls import FloatingControls
from overlay import GlowOverlay, TOP_MARGIN
from settings_window import SettingsWindow


class WindowsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.app = QApplication.instance() or QApplication([])

    def test_overlay_uses_topmost_click_through_flags(self) -> None:
        overlay = GlowOverlay(AppState())
        flags = overlay.windowFlags()

        self.assertTrue(
            flags & Qt.WindowType.WindowTransparentForInput
        )
        self.assertTrue(flags & Qt.WindowType.WindowStaysOnTopHint)

    def test_overlay_leaves_space_below_the_top(self) -> None:
        overlay = GlowOverlay(AppState())
        screen = overlay.screen()

        self.assertIsNotNone(screen)
        self.assertEqual(
            overlay.geometry().top(),
            screen.availableGeometry().top() + TOP_MARGIN,
        )

    def test_floating_controls_are_topmost_and_interactive(self) -> None:
        controls = FloatingControls(AppState())
        flags = controls.windowFlags()

        self.assertTrue(flags & Qt.WindowType.WindowStaysOnTopHint)
        self.assertFalse(flags & Qt.WindowType.WindowTransparentForInput)
        self.assertEqual(controls.size().width(), 260)
        self.assertEqual(controls.size().height(), 44)
        self.assertEqual(
            controls.close_button.objectName(),
            "miniCloseButton",
        )

    def test_floating_controls_close_button_closes_app(self) -> None:
        controls = FloatingControls(AppState())
        closed = []
        controls.closed.connect(lambda: closed.append(True))

        controls.close_button.click()

        self.assertEqual(closed, [True])

    def test_floating_controls_use_top_right_clearance(self) -> None:
        controls = FloatingControls(AppState())
        controls.show()
        self.app.processEvents()
        geometry = controls.geometry()
        screen = controls.screen()

        self.assertIsNotNone(screen)
        available = screen.availableGeometry()
        self.assertEqual(
            geometry.right(),
            available.right() - 25,
        )
        self.assertEqual(
            geometry.top(),
            available.top()
            + TOP_MARGIN
            + controls.state.border_width
            + 40,
        )

    def test_floating_controls_have_visible_frosted_background(self) -> None:
        controls = FloatingControls(AppState())
        controls.show()
        self.app.processEvents()

        image = QImage(
            controls.size(),
            QImage.Format.Format_ARGB32,
        )
        image.fill(Qt.GlobalColor.transparent)
        controls.render(image)

        pixel = image.pixelColor(10, controls.height() // 2)
        self.assertGreater(pixel.alpha(), 150)
        self.assertGreater(pixel.red(), 220)
        self.assertGreater(pixel.blue(), 220)

    def test_overlay_renders_a_transparent_center(self) -> None:
        state = AppState()
        state.set_border_width(20)
        state.set_enabled(True)
        overlay = GlowOverlay(state)
        overlay.resize(200, 200)
        overlay.show()
        self.app.processEvents()

        image = QImage(
            200,
            200,
            QImage.Format.Format_ARGB32,
        )
        image.fill(Qt.GlobalColor.transparent)
        overlay.render(image)

        self.assertEqual(image.pixelColor(100, 0).alpha(), 255)
        self.assertEqual(image.pixelColor(100, 100).alpha(), 0)

    def test_overlay_hovers_clear_a_spot(self) -> None:
        state = AppState()
        state.set_enabled(True)
        overlay = GlowOverlay(state)
        overlay.resize(200, 200)
        overlay._hover_pos = QPointF(100.0, 5.0)
        overlay.show()
        self.app.processEvents()

        image = QImage(200, 200, QImage.Format.Format_ARGB32)
        image.fill(Qt.GlobalColor.transparent)
        overlay.render(image)

        self.assertEqual(image.pixelColor(100, 5).alpha(), 0)

    def test_hover_clear_is_a_wide_straight_strip(self) -> None:
        state = AppState()
        state.set_border_width(80)
        overlay = GlowOverlay(state)
        overlay.resize(500, 300)
        overlay._hover_pos = QPointF(250.0, 5.0)

        clear_rect = overlay._hover_clear_rect()

        self.assertIsNotNone(clear_rect)
        self.assertGreater(clear_rect.width(), 200.0)
        self.assertEqual(clear_rect.height(), 80.0)

    def test_settings_window_syncs_to_shared_state(self) -> None:
        state = AppState()
        settings = SettingsWindow(state)

        state.set_brightness(33)
        state.set_border_width(120)

        self.assertEqual(settings.brightness_slider.value(), 33)
        self.assertEqual(settings.width_slider.value(), 120)

    def test_settings_window_has_standard_windows_buttons(self) -> None:
        settings = SettingsWindow(AppState())
        flags = settings.windowFlags()

        self.assertTrue(flags & Qt.WindowType.WindowMinimizeButtonHint)
        self.assertTrue(flags & Qt.WindowType.WindowMaximizeButtonHint)
        self.assertTrue(flags & Qt.WindowType.WindowCloseButtonHint)

    def test_power_button_and_toggle_share_state(self) -> None:
        state = AppState()
        settings = SettingsWindow(state)

        settings.power_button.click()
        self.assertTrue(state.enabled)
        self.assertTrue(settings.toggle.isChecked())
        self.assertTrue(settings.power_button._active)

        settings.toggle.setChecked(False)
        self.assertFalse(state.enabled)
        self.assertFalse(settings.power_button._active)


if __name__ == "__main__":
    unittest.main()

