# Glow

Glow is a Windows desktop app that uses the laptop screen as a light for video calls. The current milestone provides a soft, rounded-rectangle screen-edge overlay, a compact floating controller, and a full Fluent-style settings window.

The app adjusts its own pixels, not monitor hardware brightness. It does not access the camera, record video or audio, or send data to a server.

## Tested setup

- Windows
- Python 3.14.11
- PySide6 6.12.1

## Install and run

Use Git Bash:

```bash
py -m venv venv
source venv/Scripts/activate
python -m pip install -r requirements.txt
python main.py
```

If PowerShell blocks activation, run the environment's Python directly:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe main.py
```

The light starts off. Use the floating control inside the transparent center, 40 px below the top-right ring band, to turn it on and adjust brightness. Its gear button opens settings, and its `×` button closes the app and removes the overlay. Settings provide colors, blend, color intensity, border width, and presets.

The overlay uses the screen's available area, leaving a small margin around the taskbar area and 50 px of space at the top. It is a strongly rounded-rectangle ring with a bright white core that fades to light blue at its outer and inner edges. The center remains transparent.

The overlay is click-through. When the cursor moves over the ring, a wide rectangular strip aligned with the nearest edge becomes transparent until the cursor leaves the ring. The app polls the Windows cursor position without capturing mouse input or call-app data.

## Colors and preferences

- The settings window contains two color pickers, separate intensity sliders, a blend slider, and warm, cool, soft-pink, peach, and pure-white presets.
- The gradient bar and laptop preview update live with the selected colors, intensity, blend, brightness, and on/off state.
- The floating controller and settings window share the same application state.
- The floating controller uses a translucent cool-white/lavender frosted background with a thin light border and soft drop shadow. The power button emits a soft pink glow while the light is on.
- Valid settings are saved to `%LOCALAPPDATA%\Glow\settings.json`.
- Missing or invalid values recover to safe defaults. The light always starts off.

## Run tests

```bash
source venv/Scripts/activate
python -m unittest discover -s tests -v
```

## Camera comparison

This is a manual test because the app never accesses the camera.

1. Use the same room, laptop screen brightness, camera position, distance, and subject for both captures.
2. Turn the Glow light off and capture a normal camera image.
3. Turn it on with the default 72 px border and capture another image.
4. Repeat at several widths, such as 40 px, 72 px, and 120 px.
5. Record whether the face is noticeably brighter, whether the light looks natural, and the best width.

If the screen border does not make a useful difference, stop and revisit a wider lighting area before building the full settings UI.

## Windows call-app test

Test with the real call apps you use. Confirm that:

- the overlay stays above normal windows;
- the overlay does not block clicks or text input;
- the floating control remains interactive;
- full-screen calls and windowed calls both behave correctly;
- screen sharing does not unexpectedly include a control or overlay;
- external monitor changes and sleep/wake do not leave the control off-screen.

The overlay uses Qt's `WindowTransparentForInput` flag. Real call-app testing is required because input behavior can differ by Windows application.

## Project references

- [Developer task and visual brief](docs/Glow-Developer-Task.pdf)
- [Settings mockup](assets/settings-mockup.jpg)
- [In-call mockup](assets/in-call-mockup.jpg)
