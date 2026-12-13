import json
import os
import warnings
from pathlib import Path

from app_state import (
    DEFAULT_BORDER_WIDTH,
    DEFAULT_BRIGHTNESS,
    DEFAULT_COLOR_A,
    DEFAULT_COLOR_A_INTENSITY,
    DEFAULT_COLOR_B,
    DEFAULT_COLOR_B_INTENSITY,
    DEFAULT_MIX,
    normalize_hex_color,
)


DEFAULT_SETTINGS = {
    "brightness": DEFAULT_BRIGHTNESS,
    "color_a": DEFAULT_COLOR_A,
    "color_b": DEFAULT_COLOR_B,
    "mix": DEFAULT_MIX,
    "border_width": DEFAULT_BORDER_WIDTH,
    "color_a_intensity": DEFAULT_COLOR_A_INTENSITY,
    "color_b_intensity": DEFAULT_COLOR_B_INTENSITY,
}


def default_settings_path() -> Path:
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        return Path(local_app_data) / "Glow" / "settings.json"

    return Path.home() / "AppData" / "Local" / "Glow" / "settings.json"


def _valid_integer(value, minimum: int, maximum: int) -> bool:
    return (
        isinstance(value, int)
        and not isinstance(value, bool)
        and minimum <= value <= maximum
    )


def validate_settings(values: object) -> dict:
    if not isinstance(values, dict):
        warnings.warn(
            "Glow settings were invalid; using defaults.",
            RuntimeWarning,
        )
        return DEFAULT_SETTINGS.copy()

    validated = DEFAULT_SETTINGS.copy()
    if "brightness" in values and _valid_integer(
        values["brightness"], 0, 100
    ):
        validated["brightness"] = values["brightness"]
    elif "brightness" in values:
        warnings.warn(
            "Invalid Glow brightness setting; using default.",
            RuntimeWarning,
        )

    if "border_width" in values and _valid_integer(
        values["border_width"], 20, 400
    ):
        validated["border_width"] = values["border_width"]
    elif "border_width" in values:
        warnings.warn(
            "Invalid Glow border width setting; using default.",
            RuntimeWarning,
        )

    if "color_a_intensity" in values and _valid_integer(
        values["color_a_intensity"], 0, 100
    ):
        validated["color_a_intensity"] = values["color_a_intensity"]
    elif "color_a_intensity" in values:
        warnings.warn(
            "Invalid Glow color A intensity; using default.",
            RuntimeWarning,
        )

    if "color_b_intensity" in values and _valid_integer(
        values["color_b_intensity"], 0, 100
    ):
        validated["color_b_intensity"] = values["color_b_intensity"]
    elif "color_b_intensity" in values:
        warnings.warn(
            "Invalid Glow color B intensity; using default.",
            RuntimeWarning,
        )

    if "mix" in values:
        mix = values["mix"]
        if (
            isinstance(mix, (int, float))
            and not isinstance(mix, bool)
            and 0.0 <= float(mix) <= 1.0
        ):
            validated["mix"] = float(mix)
        else:
            warnings.warn(
                "Invalid Glow blend setting; using default.",
                RuntimeWarning,
            )

    for key in ("color_a", "color_b"):
        if key in values:
            try:
                validated[key] = normalize_hex_color(values[key])
            except (TypeError, ValueError):
                warnings.warn(
                    f"Invalid Glow {key} setting; using default.",
                    RuntimeWarning,
                )

    return validated


class SettingsStore:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or default_settings_path()

    def load(self) -> dict:
        try:
            with self.path.open("r", encoding="utf-8") as settings_file:
                values = json.load(settings_file)
        except FileNotFoundError:
            return DEFAULT_SETTINGS.copy()
        except (OSError, json.JSONDecodeError) as error:
            warnings.warn(
                f"Could not read Glow settings; using defaults: {error}",
                RuntimeWarning,
            )
            return DEFAULT_SETTINGS.copy()

        return validate_settings(values)

    def save(self, values: dict) -> None:
        validated = validate_settings(values)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = self.path.with_suffix(".tmp")
        with temporary_path.open("w", encoding="utf-8") as settings_file:
            json.dump(validated, settings_file, indent=2)
            settings_file.write("\n")
        temporary_path.replace(self.path)
