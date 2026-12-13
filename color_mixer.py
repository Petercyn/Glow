from collections.abc import Sequence


def _validate_rgb(rgb: Sequence[int]) -> tuple[int, int, int]:
    if len(rgb) != 3:
        raise ValueError("RGB values must contain three channels.")

    channels = tuple(rgb)
    if any(
        isinstance(channel, bool)
        or not isinstance(channel, int)
        or channel < 0
        or channel > 255
        for channel in channels
    ):
        raise ValueError("RGB channels must be integers from 0 to 255.")

    return channels


def _validate_mix(mix: float) -> float:
    if isinstance(mix, bool) or not isinstance(mix, (int, float)):
        raise TypeError("Mix must be a number.")

    normalized = float(mix)
    if normalized < 0.0 or normalized > 1.0:
        raise ValueError("Mix must be between 0 and 1.")

    return normalized


def _validate_brightness(brightness: int) -> int:
    if isinstance(brightness, bool) or not isinstance(brightness, int):
        raise TypeError("Brightness must be an integer.")

    if brightness < 0 or brightness > 100:
        raise ValueError("Brightness must be between 0 and 100.")

    return brightness


def hex_to_rgb(color: str) -> tuple[int, int, int]:
    if not isinstance(color, str):
        raise TypeError("Color must be a string.")

    normalized = color.upper()
    if (
        len(normalized) != 7
        or normalized[0] != "#"
        or any(character not in "0123456789ABCDEF" for character in normalized[1:])
    ):
        raise ValueError("Color must use #RRGGBB format.")

    return tuple(
        int(normalized[index : index + 2], 16) for index in (1, 3, 5)
    )


def mix_rgb(
    color_a: Sequence[int], color_b: Sequence[int], mix: float
) -> tuple[int, int, int]:
    rgb_a = _validate_rgb(color_a)
    rgb_b = _validate_rgb(color_b)
    normalized_mix = _validate_mix(mix)

    return tuple(
        round(channel_a * (1.0 - normalized_mix) + channel_b * normalized_mix)
        for channel_a, channel_b in zip(rgb_a, rgb_b)
    )


def apply_brightness(
    rgb: Sequence[int], brightness: int
) -> tuple[int, int, int]:
    channels = _validate_rgb(rgb)
    normalized_brightness = _validate_brightness(brightness)

    return tuple(
        round(channel * normalized_brightness / 100.0) for channel in channels
    )


def mix_and_brightness(
    color_a: Sequence[int],
    color_b: Sequence[int],
    mix: float,
    brightness: int,
) -> tuple[int, int, int]:
    return apply_brightness(mix_rgb(color_a, color_b, mix), brightness)

