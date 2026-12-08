"""
NewYear_Rain — Unicode digital rain screensaver / live wallpaper
Copyright (C) 2026 GREG

Based on the "GreenRainComponent" from OpenMediaVault:
Copyright (C) 2009-2022 Volker Theile <volker.theile@openmediavault.org>

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.
"""

import os
import sys
import json
import random
import subprocess
import threading
import pygame
import tkinter as tk
from tkinter import colorchooser, messagebox, ttk

CONFIG_PATH = os.path.join(os.path.expanduser("~"), ".omv_matrix_saver.json")

SCRIPTS = {
    "ascii":     ("Спецсимволы и Латиница", [(0x0021, 0x007E)]),
    "digits":    ("Цифры (0-9)", [(0x0030, 0x0039)]),
    "latin_ext": ("Вся латиница (Ä, Ñ, ß, Ŋ, Ệ, ʃ)", [
        (0x0041, 0x005A), (0x0061, 0x007A),
        (0x00C0, 0x00D6), (0x00D8, 0x00F6),
        (0x00F8, 0x02AF), (0x1E00, 0x1EFF),
    ]),
    "cyrillic":  ("Кириллица", [(0x0410, 0x044F)]),
    "arabic":    ("Арабский", [(0x0621, 0x064A)]),
    "georgian":  ("Грузинский", [(0x10D0, 0x10F0)]),
    "armenian":  ("Армянский", [(0x0531, 0x0556), (0x0561, 0x0587)]),
    "sanskrit":  ("Санскрит", [(0x0904, 0x0939)]),
    "chinese":   ("Китайский", [(0x4E00, 0x4F50)]),
    "korean":    ("Корейский", [(0xAC00, 0xAC80)]),
    "japanese":  ("Японский", [(0x30A0, 0x30FF)]),
    "khmer":     ("Камбоджа (Кхмерский)", [(0x1780, 0x17A2)]),
}

# Новогодняя палитра: «снежинки» на зимнем небе
DEFAULT_CONFIG = {
    "enabled_scripts": ["armenian", "georgian", "arabic", "chinese"],
    "palette": ["#5dacdf", "#a8e0ff", "#c8a030"],  # голубой, иней, золотая гирлянда
    "head_color": "#a8e0ff",                        # голова — светлый иней
    "background_color": "#050a14",                  # зимнее ночное небо
    "accent_probability": 0.25,                     # 25% колонок — золотые
    "font_size": 16,
    "interval_ms": 130,                             # медленнее = больше похоже на снег
    "fade_factor": 0.03,                            # длинный шлейф (снежинка тает)
    "brightness": 1.0,
    "column_density": 0.85,
    "wallpaper_mode": False,
}


# ─── Валидация ────────────────────────────────────────────────────────────────

def _is_hex(s):
    if not isinstance(s, str) or not s.startswith("#") or len(s) not in (4, 7):
        return False
    try:
        int(s[1:], 16)
        return True
    except ValueError:
        return False


def load_config():
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            valid = [s for s in data.get("enabled_scripts", []) if s in SCRIPTS]
            if not valid:
                valid = ["ascii"]
            data["enabled_scripts"] = valid
            palette = data.get("palette")
            if not isinstance(palette, list) or not palette:
                data["palette"] = DEFAULT_CONFIG["palette"]
            else:
                cleaned = [c for c in palette if _is_hex(c)]
                data["palette"] = cleaned or DEFAULT_CONFIG["palette"]
            for k in ("head_color", "background_color"):
                if k in data and not _is_hex(data[k]):
                    del data[k]
            return {**DEFAULT_CONFIG, **data}
        except Exception:
            pass
    return DEFAULT_CONFIG.copy()


def save_config(config):
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=4, ensure_ascii=False)


def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def apply_brightness(rgb, factor):
    factor = max(0.0, min(1.0, factor))
    return tuple(max(0, min(255, int(round(c * factor)))) for c in rgb)


# ─── Шрифты: fc-list + C:\Windows\Fonts + алиасы ──────────────────────────────

_font_file_index = None
_font_cache = {}

WINDOWS_FONT_ALIASES = {
    "consola": "consolas",
    "cour": "couriernew",
    "segoeui": "segoeui",
    "arial": "arial",
    "tahoma": "tahoma",
    "sylfaen": "sylfaen",
    "msyh": "microsoftyahei",
    "msjh": "microsoftjhenghei",
    "malgun": "malgungothic",
    "msgothic": "msgothic",
    "yugothm": "yugothic",
    "yugothr": "yugothic",
    "meiryo": "meiryo",
    "simsun": "simsun",
    "nirmala": "nirmalaui",
    "mangal": "mangal",
    "khmerui": "khmerui",
    "daunpenh": "daunpenh",
    "dejavusans": "dejavusans",
    "dejavusansmono": "dejavusansmono",
}

SCRIPT_FONT_GROUP = {
    "ascii": "mono", "digits": "mono", "latin_ext": "mono", "cyrillic": "mono",
    "chinese": "chinese", "japanese": "japanese", "korean": "korean",
    "sanskrit": "sanskrit", "khmer": "khmer",
    "arabic": "arabic", "georgian": "georgian", "armenian": "armenian",
}

FONT_GROUPS = {
    "mono": [
        "consolas", "dejavusansmono", "liberationmono", "couriernew",
        "freesans", "notosansmono", "monospace"
    ],
    "chinese": [
        "notosansmonocjksc", "notosanscjksc", "notosanssc", "notosanscjk",
        "sourcehansanssc", "microsoftyahei", "microsoftjhenghei",
        "wenquanyimicrohei", "wenquanyizenhei", "simsun"
    ],
    "japanese": [
        "notosansmonocjkjp", "notosanscjkjp", "notosansjp", "notosanscjk",
        "sourcehansansjp", "yugothic", "meiryo", "msgothic", "hiraginosans"
    ],
    "korean": [
        "notosansmonocjkkr", "notosanscjkkr", "notosanskr", "notosanscjk",
        "sourcehansanskr", "malgungothic", "gulim", "batang", "applegothic"
    ],
    "sanskrit": [
        "notosansdevanagari", "nirmalaui", "mangal", "lohitdevanagari",
        "samyakdevanagari", "gargi", "kalimati"
    ],
    "khmer": [
        "notosanskhmer", "khmerui", "daunpenh", "khmeros",
        "khmerossystem", "khmerosmuol"
    ],
    "arabic": [
        "notosansarabic", "notosansnaskharabic", "amiri", "segoeui",
        "arial", "tahoma", "scheherazade"
    ],
    "georgian": [
        "notosansgeorgian", "sylfaen", "segoeui", "dejavusans"
    ],
    "armenian": [
        "notosansarmenian", "sylfaen", "segoeui", "dejavusans"
    ],
}


def _normalize_name(name):
    return name.lower().replace(" ", "").replace("-", "").replace(",", "")


def _build_font_index():
    global _font_file_index
    if _font_file_index is not None:
        return _font_file_index
    idx = {}

    # 1. fc-list (Linux / macOS / WSL с fontconfig)
    out = ""
    try:
        out = subprocess.check_output(
            ["fc-list", "-f", "%{family}|%{file}\n"],
            stderr=subprocess.DEVNULL, timeout=5,
        ).decode("utf-8", "replace")
    except Exception as e:
        print(f"[fonts] fc-list недоступен ({e}), используем системный поиск", file=sys.stderr)

    for line in out.splitlines():
        if "|" not in line:
            continue
        families, path = line.rsplit("|", 1)
        path = path.strip()
        if not os.path.exists(path):
            continue
        for fam in families.split(","):
            key = _normalize_name(fam)
            if key:
                idx.setdefault(key, path)

    # 2. Обход папок шрифтов Windows
    if os.name == "nt":
        win_dirs = [
            os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts"),
        ]
        local_appdata = os.environ.get("LOCALAPPDATA")
        if local_appdata:
            win_dirs.append(os.path.join(local_appdata, "Microsoft", "Windows", "Fonts"))

        for font_dir in win_dirs:
            if not os.path.isdir(font_dir):
                continue
            try:
                for fname in os.listdir(font_dir):
                    if not fname.lower().endswith((".ttf", ".ttc", ".otf")):
                        continue
                    full_path = os.path.join(font_dir, fname)
                    stem = _normalize_name(os.path.splitext(fname)[0])
                    if stem:
                        idx.setdefault(stem, full_path)
                        alias = WINDOWS_FONT_ALIASES.get(stem)
                        if alias:
                            idx.setdefault(alias, full_path)
            except OSError as e:
                print(f"[fonts] ошибка обхода {font_dir}: {e}", file=sys.stderr)

    _font_file_index = idx
    return idx


def _find_font_file(candidates):
    idx = _build_font_index()
    for name in candidates:
        key = _normalize_name(name)
        if key in idx:
            return idx[key]
    for name in candidates:
        key = _normalize_name(name)
        for fam, path in idx.items():
            if key and key in fam:
                return path
    return None


def _get_fonts(size):
    if size in _font_cache:
        return _font_cache[size]
    if not pygame.font.get_init():
        pygame.font.init()
    result = {}
    for script_key, group in SCRIPT_FONT_GROUP.items():
        path = _find_font_file(FONT_GROUPS[group])
        if path:
            try:
                result[script_key] = pygame.font.Font(path, size)
            except Exception as e:
                print(f"[fonts] не смог загрузить {path}: {e}", file=sys.stderr)
                result[script_key] = None
        else:
            result[script_key] = None
    _font_cache[size] = result
    return result

def show_font_diagnostics(size=15):
    pygame.font.init()
    fonts = _get_fonts(size)
    idx = _build_font_index()
    lines = [f"Найдено системных семейств/файлов: {len(idx)}\n"]
    for script_key, fnt in fonts.items():
        label = SCRIPTS[script_key][0]
        if fnt is None:
            lines.append(f"❌  {label}: ШРИФТ НЕ НАЙДЕН")
        else:
            path = _find_font_file(FONT_GROUPS[SCRIPT_FONT_GROUP[script_key]])
            lines.append(f"✅  {label}: {os.path.basename(path or '?')}")
    messagebox.showinfo("Диагностика шрифтов", "\n".join(lines))

# ─── Встраивание в рабочий стол Windows (WorkerW) ─────────────────────────────

def _attach_to_windows_desktop(hwnd):
    """
    Встраивает Pygame-окно в слой WorkerW за иконками рабочего стола.
    Растягивает окно на ВСЕ мониторы (виртуальный экран).
    Возвращает True при успехе, False — если не удалось.
    """
    if os.name != "nt":
        return False
    try:
        import ctypes
        from ctypes import wintypes

        user32 = ctypes.windll.user32

        progman = user32.FindWindowW("Progman", None)
        if not progman:
            print("[wallpaper] Progman не найден", file=sys.stderr)
            return False

        result = wintypes.DWORD()
        user32.SendMessageTimeoutW(
            progman, 0x052C, 0, 0, 0x0000, 1000, ctypes.byref(result)
        )

        workerw = None

        @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
        def enum_windows_proc(tophandle, lparam):
            nonlocal workerw
            shell_view = user32.FindWindowExW(tophandle, 0, "SHELLDLL_DefView", None)
            if shell_view:
                workerw = user32.FindWindowExW(0, tophandle, "WorkerW", None)
            return True

        user32.EnumWindows(enum_windows_proc, 0)

        if not workerw:
            print("[wallpaper] WorkerW не найден, fallback на Progman", file=sys.stderr)
            workerw = progman

        GWL_EXSTYLE = -20
        WS_EX_TOOLWINDOW = 0x00000080
        ex_style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        user32.SetWindowLongW(hwnd, GWL_EXSTYLE, ex_style | WS_EX_TOOLWINDOW)

        user32.SetParent(hwnd, workerw)

        SM_CXVIRTUALSCREEN = 78
        SM_CYVIRTUALSCREEN = 79
        vw = user32.GetSystemMetrics(SM_CXVIRTUALSCREEN) or user32.GetSystemMetrics(0)
        vh = user32.GetSystemMetrics(SM_CYVIRTUALSCREEN) or user32.GetSystemMetrics(1)

        SWP_NOZORDER = 0x0004
        SWP_NOACTIVATE = 0x0010
        user32.SetWindowPos(
            hwnd, 0, 0, 0, vw, vh,
            SWP_NOZORDER | SWP_NOACTIVATE,
        )

        print(f"[wallpaper] успешно встроено в рабочий стол ({vw}x{vh})", file=sys.stderr)
        return True

    except Exception as e:
        print(f"[wallpaper] не удалось встроить в рабочий стол: {e}", file=sys.stderr)
        return False


def _detach_from_desktop(hwnd):
    """Восстанавливает родителя при закрытии."""
    if os.name != "nt" or not hwnd:
        return
    try:
        import ctypes
        user32 = ctypes.windll.user32
        user32.SetParent(hwnd, 0)
    except Exception:
        pass


# ─── Получение размеров виртуального экрана (мультимонитор) ───────────────────

def _get_virtual_screen_size():
    """Возвращает (x, y, width, height) виртуального экрана."""
    if os.name == "nt":
        import ctypes
        user32 = ctypes.windll.user32
        vx = user32.GetSystemMetrics(76)
        vy = user32.GetSystemMetrics(77)
        vw = user32.GetSystemMetrics(78)
        vh = user32.GetSystemMetrics(79)
        if not vw or not vh:
            vw = user32.GetSystemMetrics(0)
            vh = user32.GetSystemMetrics(1)
            vx, vy = 0, 0
        return vx, vy, vw, vh
    else:
        try:
            sizes = pygame.display.get_desktop_sizes()
            total_w = sum(w for w, _ in sizes)
            max_h = max(h for _, h in sizes)
            return 0, 0, total_w, max_h
        except Exception:
            info = pygame.display.Info()
            return 0, 0, info.current_w, info.current_h


# ─── Скрытие/восстановление панелей задач (мультимонитор) ─────────────────────

def _hide_taskbars():
    """Скрывает все панели задач. Возвращает список HWND для восстановления."""
    if os.name != "nt":
        return []
    try:
        import ctypes
        from ctypes import wintypes

        user32 = ctypes.windll.user32
        SW_HIDE = 0
        hidden_hwnds = []

        @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
        def enum_proc(hwnd, lparam):
            class_name = ctypes.create_unicode_buffer(256)
            user32.GetClassNameW(hwnd, class_name, 256)
            cls = class_name.value
            if cls in ("Shell_TrayWnd", "Shell_SecondaryTrayWnd"):
                user32.ShowWindow(hwnd, SW_HIDE)
                hidden_hwnds.append(hwnd)
            return True

        user32.EnumWindows(enum_proc, 0)
        if hidden_hwnds:
            print(f"[taskbar] скрыто панелей задач: {len(hidden_hwnds)}", file=sys.stderr)
        return hidden_hwnds

    except Exception as e:
        print(f"[taskbar] не удалось скрыть панели задач: {e}", file=sys.stderr)
        return []


def _show_taskbars(hwnds):
    """Восстанавливает ранее скрытые панели задач."""
    if os.name != "nt" or not hwnds:
        return
    try:
        import ctypes
        user32 = ctypes.windll.user32
        SW_SHOW = 5
        for hwnd in hwnds:
            user32.ShowWindow(hwnd, SW_SHOW)
        print(f"[taskbar] восстановлено панелей задач: {len(hwnds)}", file=sys.stderr)
    except Exception:
        pass


# ─── Нативная иконка в трее Windows (ИСПРАВЛЕННАЯ ВЕРСИЯ) ─────────────────────

def _start_native_tray(on_quit_callback):
    """
    Создаёт иконку в системном трее Windows с контекстным меню.
    Возвращает объект TrayIcon для управления (удаление иконки при выходе).

    ИСПРАВЛЕНИЯ:
    1. WM_USER = 0x0400 определён явно (в wintypes его нет)
    2. wnd_proc_cb сохраняется в state dict (защита от сборщика мусора)
    3. Добавлен NIM_SETVERSION с NOTIFYICON_VERSION_4
    4. Используется IDI_INFORMATION (32516) вместо IDI_APPLICATION (32512)
    5. Явные 64-битные argtypes/restype для WinAPI
    6. Корректное удаление иконки через NIM_DELETE при выходе
    """
    if os.name != "nt":
        return None

    try:
        import ctypes
        from ctypes import wintypes

        user32 = ctypes.windll.user32
        shell32 = ctypes.windll.shell32
        kernel32 = ctypes.windll.kernel32

        # Явные 64-битные типы для WinAPI (обязательно для x64 Python!)
        LRESULT = ctypes.c_longlong if ctypes.sizeof(ctypes.c_void_p) == 8 else ctypes.c_long
        user32.DefWindowProcW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
        user32.DefWindowProcW.restype = LRESULT
        user32.CreateWindowExW.restype = wintypes.HWND
        user32.LoadIconW.restype = wintypes.HICON

        # Константы (WM_USER = 0x0400, в wintypes его нет!)
        WM_USER = 0x0400
        WM_TRAYICON = WM_USER + 20
        WM_DESTROY = 0x0002
        WM_RBUTTONUP = 0x0205
        WM_LBUTTONDBLCLK = 0x0203
        NIM_ADD = 0x00000000
        NIM_DELETE = 0x00000002
        NIM_SETVERSION = 0x00000004
        NIF_MESSAGE = 0x00000001
        NIF_ICON = 0x00000002
        NIF_TIP = 0x00000004
        NOTIFYICON_VERSION_4 = 4
        ID_SETTINGS = 1001
        ID_EXIT = 1002

        class GUID(ctypes.Structure):
            _fields_ = [
                ("Data1", wintypes.DWORD),
                ("Data2", wintypes.WORD),
                ("Data3", wintypes.WORD),
                ("Data4", ctypes.c_byte * 8),
            ]

        class NOTIFYICONDATAW(ctypes.Structure):
            _fields_ = [
                ("cbSize", wintypes.DWORD),
                ("hWnd", wintypes.HWND),
                ("uID", wintypes.UINT),
                ("uFlags", wintypes.UINT),
                ("uCallbackMessage", wintypes.UINT),
                ("hIcon", wintypes.HICON),
                ("szTip", wintypes.WCHAR * 128),
                ("dwState", wintypes.DWORD),
                ("dwStateMask", wintypes.DWORD),
                ("szInfo", wintypes.WCHAR * 256),
                ("uVersion", wintypes.UINT),
                ("szInfoTitle", wintypes.WCHAR * 64),
                ("dwInfoFlags", wintypes.DWORD),
                ("guidItem", GUID),
                ("hBalloonIcon", wintypes.HICON),
            ]

        WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)

        class WNDCLASSW(ctypes.Structure):
            _fields_ = [
                ("style", wintypes.UINT),
                ("lpfnWndProc", WNDPROC),
                ("cbClsExtra", ctypes.c_int),
                ("cbWndExtra", ctypes.c_int),
                ("hInstance", wintypes.HINSTANCE),
                ("hIcon", wintypes.HICON),
                ("hCursor", wintypes.HANDLE),
                ("hbrBackground", wintypes.HBRUSH),
                ("lpszMenuName", wintypes.LPCWSTR),
                ("lpszClassName", wintypes.LPCWSTR),
            ]

        # Хранилище для состояния
        state = {
            "hwnd": None,
            "nid": None,
            "running": True,
            "wnd_proc_cb": None,  # ВАЖНО: сохраняем ссылку на callback (защита от GC)
        }

        def open_settings():
            """Открывает окно настроек в отдельном процессе."""
            try:
                if getattr(sys, 'frozen', False):
                    subprocess.Popen([sys.executable, "--config"],
                                     creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
                else:
                    subprocess.Popen([sys.executable, os.path.abspath(__file__), "--config"],
                                     creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
            except Exception as e:
                print(f"[tray] ошибка запуска настроек: {e}", file=sys.stderr)

        def wnd_proc(hwnd, msg, wparam, lparam):
            if msg == WM_TRAYICON:
                event_id = lparam & 0xFFFF
                if event_id == WM_RBUTTONUP:
                    menu = user32.CreatePopupMenu()
                    user32.AppendMenuW(menu, 0, ID_SETTINGS, "Настройки...")
                    user32.AppendMenuW(menu, 0x0800, 0, None)  # разделитель
                    user32.AppendMenuW(menu, 0, ID_EXIT, "Выход")

                    pt = wintypes.POINT()
                    user32.GetCursorPos(ctypes.byref(pt))

                    # SetForegroundWindow нужен, чтобы меню закрылось при клике вне его
                    user32.SetForegroundWindow(hwnd)
                    cmd = user32.TrackPopupMenu(menu, 0x0100 | 0x0002, pt.x, pt.y, 0, hwnd, None)
                    user32.DestroyMenu(menu)

                    # Возвращаем фокус (иначе меню может "зависнуть")
                    user32.PostMessageW(hwnd, 0, 0, 0)

                    if cmd == ID_SETTINGS:
                        open_settings()
                    elif cmd == ID_EXIT:
                        state["running"] = False
                        on_quit_callback()
                        user32.PostQuitMessage(0)

                elif event_id == WM_LBUTTONDBLCLK:
                    open_settings()

            elif msg == WM_DESTROY:
                user32.PostQuitMessage(0)

            return user32.DefWindowProcW(hwnd, msg, wparam, lparam)

        wnd_proc_cb = WNDPROC(wnd_proc)
        state["wnd_proc_cb"] = wnd_proc_cb  # ВАЖНО: сохраняем ссылку!

        def tray_thread():
            hinst = kernel32.GetModuleHandleW(None)
            class_name = f"NewYearRainTray_{os.getpid()}"

            wc = WNDCLASSW()
            wc.lpfnWndProc = wnd_proc_cb
            wc.hInstance = hinst
            wc.lpszClassName = class_name
            user32.RegisterClassW(ctypes.byref(wc))

            hwnd = user32.CreateWindowExW(
                0, class_name, "Tray", 0, 0, 0, 0, 0, 0, 0, hinst, None
            )
            state["hwnd"] = hwnd

            # IDI_INFORMATION = 32516 (синий круг с "i")
            hicon = user32.LoadIconW(None, ctypes.cast(32516, wintypes.LPCWSTR))

            nid = NOTIFYICONDATAW()
            nid.cbSize = ctypes.sizeof(NOTIFYICONDATAW)
            nid.hWnd = hwnd
            nid.uID = 1
            nid.uFlags = NIF_MESSAGE | NIF_ICON | NIF_TIP
            nid.uCallbackMessage = WM_TRAYICON
            nid.hIcon = hicon
            nid.szTip = "NewYear Rain (Живые обои)"

            if not shell32.Shell_NotifyIconW(NIM_ADD, ctypes.byref(nid)):
                print("[tray] не удалось добавить иконку в трей", file=sys.stderr)
                return
            
            state["nid"] = nid

            msg = wintypes.MSG()
            while state["running"] and user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
                user32.TranslateMessage(ctypes.byref(msg))
                user32.DispatchMessageW(ctypes.byref(msg))

            # Удаляем иконку из трея при выходе
            shell32.Shell_NotifyIconW(NIM_DELETE, ctypes.byref(nid))
            print("[tray] иконка удалена из трея", file=sys.stderr)

        t = threading.Thread(target=tray_thread, daemon=True)
        t.start()

        class TrayIcon:
            def __init__(self, thread, state):
                self.thread = thread
                self.state = state

            def stop(self):
                """Останавливает трей и удаляет иконку."""
                self.state["running"] = False
                if self.state["hwnd"]:
                    user32.PostMessageW(self.state["hwnd"], WM_DESTROY, 0, 0)
                self.thread.join(timeout=2)

        return TrayIcon(t, state)

    except Exception as e:
        print(f"[tray] не удалось создать иконку в трее: {e}", file=sys.stderr)
        return None


# ─── GUI настроек ─────────────────────────────────────────────────────────────

def open_settings_window():
    config = load_config()
    pygame.font.init()
    fonts = _get_fonts(config["font_size"])

    root = tk.Tk()
    root.title("Настройки NewYear Rain")
    root.resizable(False, False)

    # ── Алфавиты ──
    ttk.Label(root, text="Выберите алфавиты и символы:",
              font=("Arial", 10, "bold")).pack(pady=(15, 5), padx=20, anchor="w")
    frame_scripts = ttk.Frame(root)
    frame_scripts.pack(padx=25, fill="x")
    script_vars = {}
    for idx, (key, (label, _)) in enumerate(SCRIPTS.items()):
        available = fonts.get(key) is not None
        var = tk.BooleanVar(value=(key in config["enabled_scripts"] and available))
        script_vars[key] = var
        text = label if available else f"{label}  (шрифт не найден)"
        cb = ttk.Checkbutton(frame_scripts, text=text, variable=var)
        if not available:
            cb.state(["disabled"])
        cb.grid(row=idx // 2, column=idx % 2, sticky="w", padx=5, pady=3)

    # ── Палитра (конструктор) ──
    ttk.Label(root, text="Палитра цветов (последний = акцент с заданной вероятностью):",
              font=("Arial", 10, "bold")).pack(pady=(15, 5), padx=20, anchor="w")
    frame_palette = ttk.Frame(root)
    frame_palette.pack(padx=25, fill="x")

    palette_items = []
    initial_palette = list(config.get("palette", DEFAULT_CONFIG["palette"]))

    def _refresh_palette_list():
        for item in palette_items:
            for w in item[1:]:
                w.destroy()
        palette_items.clear()
        for i, hex_color in enumerate(initial_palette):
            lbl = ttk.Label(frame_palette, text=f"  {i+1}. {hex_color}")
            lbl.grid(row=i, column=0, sticky="w", pady=2)
            btn = tk.Button(frame_palette, bg=hex_color, width=3,
                            command=lambda idx=i: _pick_color(idx))
            btn.grid(row=i, column=1, padx=5, sticky="w")
            del_btn = tk.Button(frame_palette, text="✕", width=2,
                                command=lambda idx=i: _remove_color(idx))
            del_btn.grid(row=i, column=2, padx=2)
            palette_items.append([hex_color, lbl, btn, del_btn])
        btn_add.grid(row=len(initial_palette) + 1, column=0, columnspan=3, pady=5)
        btn_omv.grid(row=len(initial_palette) + 2, column=0, columnspan=3, pady=2)

    def _pick_color(idx):
        color = colorchooser.askcolor(title=f"Цвет {idx+1}",
                                      initialcolor=initial_palette[idx])[1]
        if color:
            initial_palette[idx] = color
            _refresh_palette_list()

    def _remove_color(idx):
        if len(initial_palette) > 1:
            initial_palette.pop(idx)
            _refresh_palette_list()

    def _add_color():
        color = colorchooser.askcolor(title="Новый цвет", initialcolor="#5dacdf")[1]
        if color:
            initial_palette.append(color)
            _refresh_palette_list()

    btn_add = ttk.Button(frame_palette, text="+ Добавить цвет", command=_add_color)
    btn_omv = ttk.Button(frame_palette, text="Сброс к OMV", command=lambda: (
        initial_palette.clear(),
        initial_palette.extend(DEFAULT_CONFIG["palette"]),
        _refresh_palette_list()
    ))
    _refresh_palette_list()

    # ── Голова, фон, вероятность акцента ──
    ttk.Label(root, text="Дополнительные цвета:",
              font=("Arial", 10, "bold")).pack(pady=(15, 5), padx=20, anchor="w")
    frame_extra = ttk.Frame(root)
    frame_extra.pack(padx=25, fill="x")

    head_hex = [config.get("head_color", "#a8e0ff")]
    bg_hex = [config.get("background_color", "#050a14")]

    def _pick_head():
        c = colorchooser.askcolor(title="Цвет «головы»", initialcolor=head_hex[0])[1]
        if c:
            head_hex[0] = c
            btn_head.config(bg=c)

    def _pick_bg():
        c = colorchooser.askcolor(title="Цвет фона", initialcolor=bg_hex[0])[1]
        if c:
            bg_hex[0] = c
            btn_bg.config(bg=c)

    ttk.Label(frame_extra, text="Цвет «головы»:").grid(row=0, column=0, sticky="w", pady=5)
    btn_head = tk.Button(frame_extra, bg=head_hex[0], width=10, command=_pick_head)
    btn_head.grid(row=0, column=1, padx=10, sticky="w")

    ttk.Label(frame_extra, text="Цвет фона:").grid(row=1, column=0, sticky="w", pady=5)
    btn_bg = tk.Button(frame_extra, bg=bg_hex[0], width=10, command=_pick_bg)
    btn_bg.grid(row=1, column=1, padx=10, sticky="w")

    ttk.Label(frame_extra, text="Вероятность акцента (%):").grid(
        row=2, column=0, sticky="w", pady=5)
    accent_prob_var = tk.IntVar(
        value=int(round(config.get("accent_probability", 0.25) * 100)))
    ttk.Spinbox(frame_extra, from_=0, to=100, increment=1,
                textvariable=accent_prob_var, width=8).grid(
        row=2, column=1, padx=10, sticky="w")

    # ── Параметры ──
    ttk.Label(root, text="Параметры анимации:",
              font=("Arial", 10, "bold")).pack(pady=(15, 5), padx=20, anchor="w")
    frame_params = ttk.Frame(root)
    frame_params.pack(padx=25, fill="x")

    ttk.Label(frame_params, text="Размер шрифта (px):").grid(
        row=0, column=0, sticky="w", pady=5)
    font_var = tk.IntVar(value=config["font_size"])
    ttk.Spinbox(frame_params, from_=8, to=60, textvariable=font_var,
                width=8).grid(row=0, column=1, padx=10)

    ttk.Label(frame_params, text="Задержка кадра (мс):").grid(
        row=1, column=0, sticky="w", pady=5)
    speed_var = tk.IntVar(value=config["interval_ms"])
    ttk.Spinbox(frame_params, from_=20, to=1000, increment=10,
                textvariable=speed_var, width=8).grid(row=1, column=1, padx=10)

    ttk.Label(frame_params, text="Длина шлейфа (1=короткий, 10=длинный):").grid(
        row=2, column=0, sticky="w", pady=5)
    tail_val = max(1, min(10, int(round((0.12 - config["fade_factor"]) * 100))))
    tail_var = tk.IntVar(value=tail_val)
    ttk.Spinbox(frame_params, from_=1, to=10, textvariable=tail_var,
                width=8).grid(row=2, column=1, padx=10)

    ttk.Label(frame_params, text="Яркость (10–100 %):").grid(
        row=3, column=0, sticky="w", pady=5)
    bright_var = tk.IntVar(value=int(round(config.get("brightness", 1.0) * 100)))
    ttk.Spinbox(frame_params, from_=10, to=100, increment=5,
                textvariable=bright_var, width=8).grid(row=3, column=1, padx=10)

    ttk.Label(frame_params, text="Плотность колонок (60–100 %):").grid(
        row=4, column=0, sticky="w", pady=5)
    density_var = tk.IntVar(value=int(round(config.get("column_density", 0.85) * 100)))
    ttk.Spinbox(frame_params, from_=60, to=100, increment=5,
                textvariable=density_var, width=8).grid(row=4, column=1, padx=10)

    # ── Режим живых обоев (только Windows) ──
    wallpaper_var = tk.BooleanVar(value=config.get("wallpaper_mode", False))
    if os.name == "nt":
        cb_wp = ttk.Checkbutton(
            frame_params,
            text="Режим живых обоев (встроить в рабочий стол Windows)",
            variable=wallpaper_var,
        )
        cb_wp.grid(row=5, column=0, columnspan=2, sticky="w", pady=5)
    else:
        ttk.Label(frame_params, text="Живые обои: только Windows",
                  foreground="gray").grid(row=5, column=0, columnspan=2, sticky="w", pady=5)

    # ── Сохранение ──
    def apply_settings():
        selected = [k for k, v in script_vars.items() if v.get() and fonts.get(k)]
        if not selected:
            selected = ["ascii"]
        fade = round(max(0.02, 0.12 - (int(tail_var.get()) * 0.01)), 3)
        brightness = max(0.1, min(1.0, int(bright_var.get()) / 100.0))
        column_density = max(0.6, min(1.0, int(density_var.get()) / 100.0))
        accent_probability = max(0.0, min(1.0, int(accent_prob_var.get()) / 100.0))
        new_cfg = {
            "enabled_scripts": selected,
            "palette": initial_palette[:],
            "head_color": head_hex[0],
            "background_color": bg_hex[0],
            "accent_probability": accent_probability,
            "font_size": int(font_var.get()),
            "interval_ms": int(speed_var.get()),
            "fade_factor": fade,
            "brightness": brightness,
            "column_density": column_density,
            "wallpaper_mode": wallpaper_var.get() if os.name == "nt" else False,
        }
        save_config(new_cfg)
        return new_cfg

    def on_save():
        apply_settings()
        root.destroy()

    def on_test():
        apply_settings()
        root.destroy()
        run_screensaver(wallpaper_mode=False)  # Тест всегда запускает скринсейвер

    def on_reset():
        if os.path.exists(CONFIG_PATH):
            try:
                os.remove(CONFIG_PATH)
            except Exception:
                pass
        root.destroy()
        open_settings_window()

    frame_btns = ttk.Frame(root)
    frame_btns.pack(pady=20)
    ttk.Button(frame_btns, text="Сохранить", command=on_save).pack(side="left", padx=6)
    ttk.Button(frame_btns, text="Тест", command=on_test).pack(side="left", padx=6)
    ttk.Button(frame_btns, text="Сброс", command=on_reset).pack(side="left", padx=6)
    ttk.Button(frame_btns, text="Диагностика",
               command=lambda: show_font_diagnostics(int(font_var.get()))
               ).pack(side="left", padx=6)

    root.mainloop()


# ─── Заставка / Живые обои (мультимонитор) ────────────────────────────────────

def run_screensaver(wallpaper_mode=False):
    # ── DPI-awareness для мультимонитора (Windows) ──
    if os.name == "nt":
        try:
            import ctypes
            # 2 = PROCESS_PER_MONITOR_DPI_AWARE (реальные физические пиксели всех мониторов)
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            try:
                ctypes.windll.user32.SetProcessDPIAware()
            except Exception:
                pass

    config = load_config()

    brightness = float(config.get("brightness", 1.0))
    column_density = float(config.get("column_density", 0.85))
    accent_probability = float(config.get("accent_probability", 0.25))

    bg_rgb = hex_to_rgb(config.get("background_color", "#050a14"))
    head_rgb = apply_brightness(hex_to_rgb(config.get("head_color", "#a8e0ff")), brightness)

    palette = config.get("palette", DEFAULT_CONFIG["palette"])
    palette_rgb = [apply_brightness(hex_to_rgb(c), brightness) for c in palette]

    font_size = config["font_size"]
    interval_ms = config["interval_ms"]
    fade_factor = config["fade_factor"]

    pygame.init()
    if not wallpaper_mode:
        pygame.mouse.set_visible(False)

    fonts = _get_fonts(font_size)
    enabled = [s for s in config["enabled_scripts"] if fonts.get(s) is not None]
    if not enabled:
        enabled = ["ascii"]

    # ── Размер виртуального экрана (все мониторы) ──
    vx, vy, width, height = _get_virtual_screen_size()
    print(f"[screen] виртуальный экран: {width}x{height} @ ({vx}, {vy})", file=sys.stderr)

    # NOFRAME вместо FULLSCREEN — иначе SDL сожмёт окно до одного монитора
    screen = pygame.display.set_mode((width, height), pygame.NOFRAME)
    pygame.display.set_caption("NewYear Rain")

    # Получаем HWND окна Pygame
    hwnd = None
    if os.name == "nt":
        try:
            hwnd = pygame.display.get_wm_info().get("window")
        except Exception:
            hwnd = None
        if not hwnd:
            import ctypes
            hwnd = ctypes.windll.user32.GetActiveWindow()

    # ── Мьютекс только для режима обоев ──
    _app_mutex = None
    if wallpaper_mode and os.name == "nt":
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            _app_mutex = kernel32.CreateMutexW(
                None, False, "Global\\NewYear2027_Rain_Wallpaper_Mutex"
            )
            if kernel32.GetLastError() == 183:  # ERROR_ALREADY_EXISTS
                kernel32.CloseHandle(_app_mutex)
                print("[app] обои уже запущены, выход", file=sys.stderr)
                sys.exit(0)
        except Exception as e:
            print(f"[app] не удалось создать мьютекс: {e}", file=sys.stderr)

    # ── Встраивание в рабочий стол (обои) ──
    attached = False
    wallpaper_hwnd = None
    if wallpaper_mode and os.name == "nt" and hwnd:
        attached = _attach_to_windows_desktop(hwnd)
        if attached:
            wallpaper_hwnd = hwnd
        else:
            print("[wallpaper] fallback: запуск в обычном режиме", file=sys.stderr)

    # ── Обычная заставка: поверх всех окон, на весь виртуальный экран ──
    hidden_taskbars = []
    if not attached and os.name == "nt" and hwnd:
        import ctypes
        user32 = ctypes.windll.user32
        user32.SetWindowPos(
            hwnd, -1, vx, vy, width, height, 0x0040
        )
        hidden_taskbars = _hide_taskbars()

    used_fonts = set(fonts[s] for s in enabled)
    tile_size = max(f.get_linesize() for f in used_fonts)
    column_step = max(1, int(round(tile_size * column_density)))

    fade_surface = pygame.Surface((width, height))
    fade_surface.fill(bg_rgb)
    fade_surface.set_alpha(max(4, int(255 * fade_factor)))

    max_stack_height = max(10, height // tile_size)
    num_columns = max(1, width // column_step + 1)

    def random_char_and_font():
        key = random.choice(enabled)
        _, ranges = SCRIPTS[key]
        start, end = random.choice(ranges)
        return chr(random.randint(start, end)), fonts[key]

    def pick_column_color():
        if len(palette_rgb) >= 2 and accent_probability > 0:
            if random.random() < accent_probability:
                return palette_rgb[-1]
            return random.choice(palette_rgb[:-1])
        return random.choice(palette_rgb)

    columns = [{
        "x": i * column_step,
        "stack_counter": random.randint(0, max_stack_height),
        "stack_height": random.randint(10, max_stack_height),
        "color": pick_column_color(),
        "prev_char": None,
        "prev_font": None,
        "prev_y": 0,
    } for i in range(num_columns)]

    screen.fill(bg_rgb)
    clock = pygame.time.Clock()
    fps = 1000 / interval_ms
    if attached:
        fps = min(fps, 30)
    start_time = pygame.time.get_ticks()
    initial_mouse_pos = pygame.mouse.get_pos()
    running = True

    def stop_screensaver():
        nonlocal running
        running = False

    # ── Нативный трей (только в режиме обоев) ──
    tray_icon = None
    if attached:
        tray_icon = _start_native_tray(stop_screensaver)

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if not attached:
                    running = False
                else:
                    if event.key in (pygame.K_ESCAPE, pygame.K_F11):
                        running = False
                    elif event.key == pygame.K_q:
                        mods = pygame.key.get_mods()
                        if mods & pygame.KMOD_CTRL:
                            running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if not attached:
                    running = False

            elif event.type == pygame.MOUSEMOTION:
                if not attached:
                    if pygame.time.get_ticks() - start_time > 500:
                        if (abs(event.pos[0] - initial_mouse_pos[0]) > 5 or
                                abs(event.pos[1] - initial_mouse_pos[1]) > 5):
                            running = False

        screen.blit(fade_surface, (0, 0))

        for col in columns:
            if col["prev_char"] is not None:
                dim_color = tuple(int(c * 0.6) for c in col["color"])
                dim = col["prev_font"].render(col["prev_char"], True, dim_color)
                screen.blit(dim, (col["x"], col["prev_y"]))

            char, fnt = random_char_and_font()
            head = fnt.render(char, True, head_rgb)
            y = col["stack_counter"] * tile_size
            screen.blit(head, (col["x"], y))

            col["prev_char"] = char
            col["prev_font"] = fnt
            col["prev_y"] = y
            col["stack_counter"] += 1

            if col["stack_counter"] >= col["stack_height"]:
                col["stack_counter"] = 0
                col["stack_height"] = random.randint(10, max_stack_height)
                col["color"] = pick_column_color()
                col["prev_char"] = None

        pygame.display.flip()
        clock.tick(fps)

    # ── Аккуратный выход ──

    # 1. Останавливаем трей
    if tray_icon:
        tray_icon.stop()

    # 2. Отсоединяем от рабочего стола
    if attached and wallpaper_hwnd:
        try:
            _detach_from_desktop(wallpaper_hwnd)
        except Exception:
            pass

    # 3. Восстанавливаем панели задач
    if hidden_taskbars:
        _show_taskbars(hidden_taskbars)

    # 4. Освобождаем мьютекс
    if _app_mutex:
        try:
            import ctypes
            ctypes.windll.kernel32.CloseHandle(_app_mutex)
        except Exception:
            pass

    pygame.mouse.set_visible(True)
    pygame.quit()
    sys.exit()


# ─── Точка входа ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    if len(sys.argv) > 1:
        arg = sys.argv[1].lower()
        if arg.startswith('/c') or arg in ('--config', '-c', '--settings'):
            open_settings_window()
        elif arg.startswith('/p'):
            sys.exit()
        elif arg in ('--wallpaper', '-w'):
            run_screensaver(wallpaper_mode=True)   # принудительно обои
        else:
            run_screensaver(wallpaper_mode=False)  # скринсейвер
    else:
        run_screensaver(wallpaper_mode=False)      # скринсейвер