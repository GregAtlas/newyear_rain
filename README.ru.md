[🇬🇧 English](README.md) | [🇷🇺 Русский](README.ru.md)

# Новый Год! и Снегопад! 🎄❄️
[![GitHub release](https://shields.io)](https://github.com)
[![GitHub all releases](https://shields.io)](https://github.com)
[![Platform](https://shields.io)](https://github.com)
[![License: GPL v3](https://shields.io)](LICENSE)

Праздничная заставка «цифровой дождь» а-ля Матрица из Unicode-символов и нативные живые обои Windows для Windows.

Вдохновлено компонентом **GreenRainComponent** из OpenMediaVault,
переписано на Python/Pygame с поддержкой множества Unicode-скриптов, графическим редактором настроек,
мультимониторным виртуальным экраном и режимом живых обоев Windows через `WorkerW`.

![NewYear_Rain Screenshot](screenshots/newyear_rain.png)

> _Армянские, грузинские, арабские и восточные иероглифы падают как снежинки на фоне зимнего ночного неба._

---

## ✨ Возможности

- **12 Unicode-скриптов** — ASCII, цифры, расширенная латиница, кириллица, арабский, грузинский, армянский,
санскрит, китайский, японский, корейский, кхмерский. Каждый скрипт использует свой оптимальный системный шрифт.
- **Зимняя палитра OMV 8 по умолчанию** — `#5dacdf` (ледяной голубой хвост), `#a8e0ff` (инейная голова),
`#c8a030` (золотая гирлянда-акцент), `#050a14` (зимнее ночное небо).
- **Визуальный конструктор палитры** — добавляйте, удаляйте и перекрашивайте любое количество цветов через GUI;
последний цвет работает как «акцент» с настраиваемой вероятностью.
- **Мультимониторный виртуальный экран** — отрисовка на всём виртуальном рабочем столе Windows
(`SM_CXVIRTUALSCREEN` / `SM_CYVIRTUALSCREEN`), охват всех мониторов (включая L-образное расположение)
и автоматическое скрытие основной и вторичных панелей задач в режиме заставки.
- **Нативные живые обои Windows** — встраивание непосредственно в слой рабочего стола `WorkerW` за иконками
через сообщение Progman `0x052C`. Скрыто из Alt+Tab и панели задач, без необходимости сторонних приложений для обоев.
- **Нативная интеграция в системный трей** — лёгкая иконка трея WinAPI (`ctypes`) возле часов с быстрым доступом
к **Настройкам** и **Выходу**, плюс защита от запуска нескольких копий (`CreateMutexW`).
- **Самовосстанавливающийся конфиг и автопоиск шрифтов** — повреждённый `~/.omv_matrix_saver.json`
автоматически восстанавливается; системные шрифты обнаруживаются через `fc-list` (Linux/macOS) и
`C:\Windows\Fonts` + `LOCALAPPDATA` (Windows) с таблицей алиасов (`msyh → Microsoft YaHei`, `yugothm → Yu Gothic` и т.д.).

---

## 🖼️ Почему «NewYear Rain»?

При включённых армянских (Մ, Յ, Ք), грузинских (ძ, ჭ, ფ), арабских (ع, غ, ق) и CJK-глифах (雪, 冬, 福)
дождь перестаёт выглядеть как «код» и начинает напоминать **падающие снежинки** — каждый глиф представляет собой
сложный орнамент из кривых и пересечений. В сочетании с зимней палитрой получается уютный новогодний компаньон для рабочего стола.

---

## 📦 Установка и использование

### 📥 1. Скачать готовую сборку для Windows (без установки Python)

Скачайте **NewYear2027_Rain.exe** (живые обои) или **NewYear2027_Rain.scr** (экранная заставка Windows) со страницы **[релизов на GitHub](https://github.com)**:

- **Живые обои:** запустите `NewYear2027_Rain.exe --wallpaper` (или `NewYear2027_Rain.exe --config` для открытия окна настроек).
- **Заставка (скринсейвер):** нажмите правой кнопкой мыши по `NewYear2027_Rain.scr` → **Установить** (или скопируйте файл в `C:\Windows\System32\`).


### 2. Запуск из исходников

Требуется **Python 3.10+** и `pygame-ce` (рекомендуется для Python 3.13+) или `pygame`:

Запуск в нужном режиме:
```bash
python ala_matrix_screensaver.py            # Run screensaver (full multi-monitor overlay)
python ala_matrix_screensaver.py --config   # Open GUI settings & font diagnostics
python ala_matrix_screensaver.py -w         # Run as Windows Live Wallpaper (with tray icon)
```

### 3. Сборка автономного .exe / .scr для Windows

```cmd
pip install pygame-ce pyinstaller
pyinstaller --onefile --windowed --name "NewYear_Rain" ala_matrix_screensaver.py
```

- ** Сборка автономного .exe (`.scr`):**
  1. Скопируйте dist\NewYear_Rain.exe и переименуйте в NewYear_Rain.scr.
  2. Правый клик по NewYear_Rain.scr → Установить (или скопируйте в C:\Windows\System32\).
  3. Откройте control desk.cpl,,@screensaver для предпросмотра или нажмите Параметры... для открытия GUI.
- **Запуск как живые обои:**
  - Создайте ярлык для NewYear_Rain.exe на Рабочем столе.
  - Щёлкните по ярлыку правой кнопкой мыши и выберите пункт «Свойства». В открывшемся окне найдите поле «Объект». Добавьте параметр --wallpaper (-w).
  - Управление или закрытие обоев через иконку в системном трее возле часов (или нажмите Esc / F11 / Ctrl+Q на рабочем столе).

---

## ⚙️ Конфигурация

![Settings GUI](screenshots/settings.png)

Настройки хранятся в ~/.omv_matrix_saver.json (см. .omv_matrix_saver.json.example для примера).
Всё можно редактировать визуально через GUI --config, включая встроенную диагностику шрифтов
для проверки, какие системные шрифты активны для каждого Unicode-скрипта.

---

## 📜  Лицензия и благодарности

- **Copyright (C) 2026 Greg**
- Based on the `GreenRainComponent` from [OpenMediaVault](https://www.openmediavault.org/) —
  Original Copyright (C) 2009–2022 **Volker Theile** `<volker.theile@openmediavault.org>`.
- Licensed under the **GNU General Public License v3.0 (GPL-3.0)**. See the [LICENSE](LICENSE) file for details.
