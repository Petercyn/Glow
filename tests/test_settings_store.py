import json
import tempfile
import unittest
import warnings
from pathlib import Path

from settings_store import DEFAULT_SETTINGS, SettingsStore


class SettingsStoreTests(unittest.TestCase):
    def test_round_trip_preserves_valid_values(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "Glow" / "settings.json"
            store = SettingsStore(path)
            values = {
                "brightness": 64,
                "color_a": "#FFE1C7",
                "color_b": "#F6A9C8",
                "mix": 0.25,
                "border_width": 120,
                "color_a_intensity": 55,
                "color_b_intensity": 45,
            }

            store.save(values)

            self.assertEqual(store.load(), values)

    def test_invalid_values_recover_to_defaults(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "settings.json"
            path.write_text(
                json.dumps({
                    "brightness": 101,
                    "color_a": "#GGGGGG",
                    "mix": "invalid",
                    "border_width": -1,
                }),
                encoding="utf-8",
            )

            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                loaded = SettingsStore(path).load()

            self.assertEqual(loaded, DEFAULT_SETTINGS)

    def test_invalid_json_recovers_to_defaults(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "settings.json"
            path.write_text("{bad json", encoding="utf-8")

            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                loaded = SettingsStore(path).load()

            self.assertEqual(loaded, DEFAULT_SETTINGS)


if __name__ == "__main__":
    unittest.main()
