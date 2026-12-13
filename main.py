import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from app_state import AppState
from floating_controls import FloatingControls
from overlay import GlowOverlay
from settings_window import SettingsWindow
from settings_store import SettingsStore


def load_stylesheet(app: QApplication) -> None:
    stylesheet = Path(__file__).with_name("styles.qss").read_text(
        encoding="utf-8"
    )
    app.setStyleSheet(stylesheet)


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Glow")
    app.setQuitOnLastWindowClosed(False)
    load_stylesheet(app)

    settings_store = SettingsStore()
    state = AppState()
    state.apply_dict(settings_store.load())

    def save_settings() -> None:
        try:
            settings_store.save(state.to_dict())
        except OSError as error:
            print(f"Could not save Glow settings: {error}")

    state.changed.connect(save_settings)
    overlay = GlowOverlay(state)
    controls = FloatingControls(state)
    settings = SettingsWindow(state)
    controls.closed.connect(app.quit)
    controls.settings_requested.connect(settings.show)

    controls.show()
    if state.enabled:
        overlay.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())

