from PySide6.QtCore import QObject, Signal


MIN_BORDER_WIDTH = 20
MAX_BORDER_WIDTH = 400
DEFAULT_BORDER_WIDTH = 72
DEFAULT_BRIGHTNESS = 75
DEFAULT_COLOR_A = "#FFE1C7"
DEFAULT_COLOR_B = "#F6A9C8"
DEFAULT_MIX = 0.5
DEFAULT_COLOR_A_INTENSITY = 70
DEFAULT_COLOR_B_INTENSITY = 33

WARM_PRESET = ("#FFE1B3", "#FFAB8C")
COOL_PRESET = ("#D8E8FF", "#BFA8FF")
SOFT_PINK_PRESET = ("#FFD7E7", "#F5A6C4")
PEACH_PRESET = ("#FFD8BE", "#FFB58E")
PURE_WHITE_PRESET = ("#FFFFFF", "#FFFFFF")


def normalize_hex_color(value: str) -> str:
    if not isinstance(value, str):
        raise TypeError("Color must be a string.")

    normalized = value.upper()
    if (
        len(normalized) != 7
        or normalized[0] != "#"
        or any(character not in "0123456789ABCDEF" for character in normalized[1:])
    ):
        raise ValueError("Color must use #RRGGBB format.")

    return normalized


def clamp_border_width(value: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("Border width must be an integer.")

    return max(MIN_BORDER_WIDTH, min(MAX_BORDER_WIDTH, value))


def clamp_brightness(value: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("Brightness must be an integer.")

    return max(0, min(100, value))


def clamp_mix(value: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("Mix must be a number.")

    return max(0.0, min(1.0, float(value)))


class AppState(QObject):
    changed = Signal()

    def __init__(self) -> None:
        super().__init__()
        self._enabled = False
        self._brightness = DEFAULT_BRIGHTNESS
        self._color_a = DEFAULT_COLOR_A
        self._color_b = DEFAULT_COLOR_B
        self._mix = DEFAULT_MIX
        self._border_width = DEFAULT_BORDER_WIDTH
        self._color_a_intensity = DEFAULT_COLOR_A_INTENSITY
        self._color_b_intensity = DEFAULT_COLOR_B_INTENSITY

    @property
    def enabled(self) -> bool:
        return self._enabled

    @property
    def brightness(self) -> int:
        return self._brightness

    @property
    def color_a(self) -> str:
        return self._color_a

    @property
    def color_b(self) -> str:
        return self._color_b

    @property
    def mix(self) -> float:
        return self._mix

    @property
    def border_width(self) -> int:
        return self._border_width

    @property
    def color_a_intensity(self) -> int:
        return self._color_a_intensity

    @property
    def color_b_intensity(self) -> int:
        return self._color_b_intensity

    def set_enabled(self, enabled: bool) -> None:
        if not isinstance(enabled, bool):
            raise TypeError("Enabled must be a boolean.")

        if enabled != self._enabled:
            self._enabled = enabled
            self.changed.emit()

    def set_brightness(self, brightness: int) -> None:
        normalized = clamp_brightness(brightness)
        if normalized != self._brightness:
            self._brightness = normalized
            self.changed.emit()

    def set_color_a(self, color: str) -> None:
        normalized = normalize_hex_color(color)
        if normalized != self._color_a:
            self._color_a = normalized
            self.changed.emit()

    def set_color_b(self, color: str) -> None:
        normalized = normalize_hex_color(color)
        if normalized != self._color_b:
            self._color_b = normalized
            self.changed.emit()

    def set_mix(self, mix: float) -> None:
        normalized = clamp_mix(mix)
        if normalized != self._mix:
            self._mix = normalized
            self.changed.emit()

    def set_border_width(self, border_width: int) -> None:
        normalized = clamp_border_width(border_width)
        if normalized != self._border_width:
            self._border_width = normalized
            self.changed.emit()

    def set_color_a_intensity(self, intensity: int) -> None:
        normalized = clamp_brightness(intensity)
        if normalized != self._color_a_intensity:
            self._color_a_intensity = normalized
            self.changed.emit()

    def set_color_b_intensity(self, intensity: int) -> None:
        normalized = clamp_brightness(intensity)
        if normalized != self._color_b_intensity:
            self._color_b_intensity = normalized
            self.changed.emit()

    def apply_preset(self, preset: tuple[str, str]) -> None:
        color_a, color_b = preset
        normalized_a = normalize_hex_color(color_a)
        normalized_b = normalize_hex_color(color_b)
        if (
            normalized_a != self._color_a
            or normalized_b != self._color_b
        ):
            self._color_a = normalized_a
            self._color_b = normalized_b
            self.changed.emit()

    def apply_dict(self, values: dict) -> None:
        self.set_brightness(values.get("brightness", DEFAULT_BRIGHTNESS))
        self.set_color_a(values.get("color_a", DEFAULT_COLOR_A))
        self.set_color_b(values.get("color_b", DEFAULT_COLOR_B))
        self.set_mix(values.get("mix", DEFAULT_MIX))
        self.set_border_width(
            values.get("border_width", DEFAULT_BORDER_WIDTH)
        )
        self.set_color_a_intensity(
            values.get(
                "color_a_intensity",
                DEFAULT_COLOR_A_INTENSITY,
            )
        )
        self.set_color_b_intensity(
            values.get(
                "color_b_intensity",
                DEFAULT_COLOR_B_INTENSITY,
            )
        )

    def to_dict(self) -> dict:
        return {
            "brightness": self.brightness,
            "color_a": self.color_a,
            "color_b": self.color_b,
            "mix": self.mix,
            "border_width": self.border_width,
            "color_a_intensity": self.color_a_intensity,
            "color_b_intensity": self.color_b_intensity,
        }

