import unittest

from color_mixer import apply_brightness, mix_rgb


class ColorMixerTests(unittest.TestCase):
    def test_mix_endpoints(self) -> None:
        red = (255, 0, 0)
        blue = (0, 0, 255)

        self.assertEqual(mix_rgb(red, blue, 0.0), red)
        self.assertEqual(mix_rgb(red, blue, 1.0), blue)

    def test_mix_midpoint(self) -> None:
        self.assertEqual(
            mix_rgb((255, 0, 0), (0, 0, 255), 0.5),
            (128, 0, 128),
        )

    def test_brightness_is_applied_to_each_channel(self) -> None:
        self.assertEqual(
            apply_brightness((255, 255, 255), 50),
            (128, 128, 128),
        )


if __name__ == "__main__":
    unittest.main()

