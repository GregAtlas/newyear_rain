 [🇬🇧 English](README.md) | [🇷🇺 Русский](README.ru.md)
 [![GitHub release](https://shields.io)](https://github.com)
 [![GitHub all releases](https://shields.io)](https://github.com)
 [![Platform](https://shields.io)](https://github.com)
 [![License: GPL v3](https://shields.io)](LICENSE)


# NewYear_Rain 🎄❄️

A festive Unicode digital rain screensaver & native Windows live wallpaper for Windows.

Inspired by the **GreenRainComponent** from [OpenMediaVault](https://www.openmediavault.org/),
rewritten in Python/Pygame with multi-script Unicode support, a GUI settings editor,
multi-monitor virtual screen support, and Windows `WorkerW` live wallpaper mode.

![NewYear_Rain Screenshot](screenshots/newyear_rain.png)

> *Armenian, Georgian, Arabic and CJK glyphs falling like snowflakes on a winter-night sky.*

---

## ✨ Features

- **12 Unicode scripts** — ASCII, Digits, Extended Latin, Cyrillic, Arabic, Georgian, Armenian,
  Sanskrit, Chinese, Japanese, Korean, Khmer. Each script uses its own optimal system font.
- **OMV 8 winter palette by default** — `#5dacdf` (ice blue trail), `#a8e0ff` (frost head),
  `#c8a030` (golden garland accent), `#050a14` (winter-night background).
- **Visual Palette Constructor** — add, remove, and recolor any number of colors via GUI; the last color
  acts as the "accent" with configurable probability.
- **Multi-monitor virtual screen** — renders across the entire Windows virtual desktop
  (`SM_CXVIRTUALSCREEN` / `SM_CYVIRTUALSCREEN`), covering all monitors (including L-shaped layouts)
  and automatically hiding primary and secondary taskbars in screensaver mode.
- **Native Windows Live Wallpaper** — embeds directly into the desktop `WorkerW` layer behind desktop
  icons using the `0x052C` Progman message. Hidden from Alt+Tab and taskbar, with zero third-party wallpaper apps required.
- **Native System Tray Integration** — lightweight WinAPI tray icon (`ctypes`) near the clock with
  quick access to **Settings** and **Exit**, plus single-instance protection (`CreateMutexW`).
- **Self-healing Config & Font Auto-Discovery** — corrupted `~/.omv_matrix_saver.json` is auto-repaired;
  system fonts are discovered via `fc-list` (Linux/macOS) and `C:\Windows\Fonts` + `LOCALAPPDATA`
  (Windows) with an alias table (`msyh → Microsoft YaHei`, `yugothm → Yu Gothic`, etc.).

---

## 🖼️ Why "NewYear Rain"?

With Armenian (Մ, Յ, Ք), Georgian (ძ, ჭ, ფ), Arabic (ع, غ, ق) and CJK (雪, 冬, 福) glyphs enabled,
the rain stops looking like "code" and starts looking like **falling snowflakes** — each glyph is
an intricate ornament of curves and crossings. Combined with the winter palette, it becomes a
cozy New Year desktop companion.

---

## 📦 Installation & Usage

### 📥 1. Download Ready-to-Use Windows Build (No Python Required)

Download **NewYear2027_Rain.exe** (Live Wallpaper & Configurator) or **NewYear2027_Rain.scr** (Windows Screensaver) directly from **[GitHub Releases](https://github.com)**:

- **Live Wallpaper:** Run `NewYear2027_Rain.exe --wallpaper` (or `NewYear2027_Rain.exe --config` to open settings).
- **Screensaver:** Right-click `NewYear2027_Rain.scr` → **Install** (or copy to `C:\Windows\System32\`).

### 2. Run from Source

Requires **Python 3.10+** and `pygame-ce` (recommended for Python 3.13+) or `pygame`:

```bash
pip install pygame-ce
```

Run in your preferred mode:
```bash
python ala_matrix_screensaver.py            # Run screensaver (full multi-monitor overlay)
python ala_matrix_screensaver.py --config   # Open GUI settings & font diagnostics
python ala_matrix_screensaver.py -w         # Run as Windows Live Wallpaper (with tray icon)
```

### 3. Build Standalone Windows `.exe` / `.scr`

```cmd
pip install pygame-ce pyinstaller
pyinstaller --onefile --windowed --name "NewYear_Rain" ala_matrix_screensaver.py
```

- **Install as Windows Screensaver (`.scr`):**
  1. Copy `dist\NewYear_Rain.exe` and rename it to `NewYear_Rain.scr`.
  2. Right-click `NewYear_Rain.scr` → **Install** (or copy it to `C:\Windows\System32\`).
  3. Open `control desk.cpl,,@screensaver` to preview or click **Settings...** to open the GUI.
- **Run as Live Wallpaper:**
  - Launch `NewYear_Rain.exe --wallpaper` (or create a shortcut with `--wallpaper` in `shell:startup`).
  - Manage or close the wallpaper via the **system tray icon** near the clock (or press `Esc` / `F11` / `Ctrl+Q` on the desktop).

---

## ⚙️ Configuration

![Settings GUI](screenshots/settings.png)

Settings are stored in `~/.omv_matrix_saver.json` (see `.omv_matrix_saver.json.example` for reference).
You can edit everything visually through the `--config` GUI, including built-in **Font Diagnostics**
to verify which system fonts are active for each Unicode script.

---

## 📜 License & Credits

- **Copyright (C) 2026 Greg**
- Based on the `GreenRainComponent` from [OpenMediaVault](https://www.openmediavault.org/) —
  Original Copyright (C) 2009–2022 **Volker Theile** `<volker.theile@openmediavault.org>`.
- Licensed under the **GNU General Public License v3.0 (GPL-3.0)**. See the [LICENSE](LICENSE) file for details.
