import unittest

from app_state import (
    AppState,
    DEFAULT_BORDER_WIDTH,
    MAX_BORDER_WIDTH,
    MIN_BORDER_WIDTH,
)


class AppStateTests(unittest.TestCase):
    def test_starts_with_light_off(self) -> None:
        state = AppState()

        self.assertFalse(state.enabled)
        self.assertEqual(state.border_width, DEFAULT_BORDER_WIDTH)

    def test_changed_signal_emits_once_for_a_value_change(self) -> None:
        state = AppState()
        notifications = []
        state.changed.connect(lambda: notifications.append(True))

        state.set_enabled(True)
        state.set_enabled(True)

        self.assertEqual(notifications, [True])

    def test_border_width_is_clamped_to_supported_range(self) -> None:
        state = AppState()

        state.set_border_width(MIN_BORDER_WIDTH - 1)
        self.assertEqual(state.border_width, MIN_BORDER_WIDTH)

        state.set_border_width(MAX_BORDER_WIDTH + 1)
        self.assertEqual(state.border_width, MAX_BORDER_WIDTH)

    def test_invalid_color_is_rejected(self) -> None:
        state = AppState()

        with self.assertRaises(ValueError):
            state.set_color_a("#GGGGGG")

    def test_preset_changes_both_colors(self) -> None:
        state = AppState()

        state.apply_preset(("#D8E8FF", "#BFA8FF"))

        self.assertEqual(state.color_a, "#D8E8FF")
        self.assertEqual(state.color_b, "#BFA8FF")

    def test_additional_presets_are_valid_colors(self) -> None:
        state = AppState()

        for preset in (
            ("#FFD7E7", "#F5A6C4"),
            ("#FFD8BE", "#FFB58E"),
            ("#FFFFFF", "#FFFFFF"),
        ):
            state.apply_preset(preset)
            self.assertEqual(state.color_a, preset[0])
            self.assertEqual(state.color_b, preset[1])


if __name__ == "__main__":
    unittest.main()

