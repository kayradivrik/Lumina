import os
import sys
import json
import time
import shutil
import ctypes
import threading
import gc
import winreg
import urllib.request
from ctypes import wintypes

# --- High-DPI Farkındalığı (Tkinter başlatılmadan önce çağrılmalıdır) ---
def enable_dpi_awareness():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)  # PROCESS_PER_MONITOR_DPI_AWARE
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass

enable_dpi_awareness()

import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import pystray

try:
    import psutil
    HAS_PSUTIL = True
except Exception:
    HAS_PSUTIL = False

# --- PyCAW Core Audio API ---
try:
    import comtypes
    from pycaw.pycaw import AudioUtilities
    HAS_AUDIO = True
except Exception:
    HAS_AUDIO = False

APP_NAME = "Lumina"
APP_VERSION = "5.0.1"
APP_AUTHOR = "Kayra"
GITHUB_REPO = "kayradivrik/Lumina"
REG_RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
CONFIG_FILE = os.path.join(os.environ.get('LOCALAPPDATA', os.path.expanduser('~')), 'Lumina_config.json')
MUTEX_NAME = "Local\\LuminaControlCenter_SingleInstance_Mutex"
WAKEUP_EVENT_NAME = "Local\\LuminaControlCenter_Wakeup_Event"

# --- Çoklu Dil Sözlüğü (i18n) ---
STRINGS = {
    "tr": {
        "tab_display": "Kontrol",
        "tab_settings": "Ayarlar",
        "p_cinema": "Sinema",
        "p_office": "Ofis",
        "p_boost": "Film & Boost",
        "p_dark_mode": "Dev-C++ Koyu",
        "brightness": "Ekran Parlaklığı",
        "monitor_short": "M{idx}",
        "night_light": "Gece Işığı",
        "volume": "Sistem Sesi",
        "hotkey_hint": "{mod} + Oklar: Parlaklık/Ses • B: Boost • M: Sessiz • N: Gece",
        "btn_reset": "Varsayılan",
        "btn_quit": "Çıkış",
        "startup": "Windows Başlangıcında Çalıştır",
        "auto_night": "Akıllı Gece Modu (20:00 - 08:00)",
        "battery_saver": "Pil Koruma Modu (Pilde %50)",
        "dark_titlebars": "Eski Pencerelerin Başlık Çubuğunu Koyu Yap",
        "lang_title": "Arayüz Dili:",
        "hotkey_mod_title": "Kısayol Tuşları:",
        "version_status": "Sürüm",
        "check_updates": "Güncellemeleri Denetle",
        "checking": "Denetleniyor...",
        "latest": "En son sürümdesiniz ✓",
        "update_available": "Yeni Sürüm Mevcut!",
        "conn_error": "Bağlantı kurulamadı",
        "osd_brightness": "Ekran Parlaklığı",
        "osd_volume": "Sistem Sesi",
        "osd_mute": "Sessiz Mod",
        "osd_boost_on": "Film & Ses Boost Açık",
        "osd_boost_off": "Önceki Ses Ayarına Dönüldü",
        "osd_dark_on": "Dev-C++ Koyu Tema Uygulandı",
        "osd_dark_off": "Dev-C++ Orijinal Tema Geri Yüklendi",
        "osd_night_on": "Gece Işığı Açık",
        "osd_night_off": "Gece Işığı Kapalı",
        "osd_reset": "Varsayılan Ayarlara Sıfırlandı",
        "osd_battery": "Pil Tasarruf Modu (%50)",
        "tray_open": "Lumina Aç / Gizle",
        "tray_boost": "Film & Boost ⚡",
        "tray_cinema": "Sinema / Gece 🌙",
        "tray_devcpp": "Dev-C++ Koyu Tema 🌗",
        "devcpp_not_found": "Dev-C++ ayar dosyası (devcpp.ini) bulunamadı.",
        "devcpp_running_title": "Dev-C++ Açık",
        "devcpp_running_msg": "Dev-C++ şu an çalışıyor.\n\nAyarların ezilmemesi için önce Dev-C++'ı kapatın, ardından bu butona tekrar tıklayın.",
        "muted_label": "Sessiz",
        "up_to_date": "v{ver} (Güncel)",
        "footer": "Lumina v{ver}"
    },
    "en": {
        "tab_display": "Control",
        "tab_settings": "Settings",
        "p_cinema": "Cinema",
        "p_office": "Office",
        "p_boost": "Movie & Boost",
        "p_dark_mode": "Dev-C++ Dark",
        "brightness": "Screen Brightness",
        "monitor_short": "M{idx}",
        "night_light": "Night Light",
        "volume": "Master Volume",
        "hotkey_hint": "{mod} + Arrows: Brightness/Vol • B: Boost • M: Mute • N: Night",
        "btn_reset": "Default",
        "btn_quit": "Exit",
        "startup": "Launch on Windows Startup",
        "auto_night": "Smart Night Schedule (20:00 - 08:00)",
        "battery_saver": "Battery Saver Auto-Dim (50%)",
        "dark_titlebars": "Force Dark Mode on Legacy Titlebars",
        "lang_title": "Language:",
        "hotkey_mod_title": "Hotkey Keys:",
        "version_status": "Version",
        "check_updates": "Check for Updates",
        "checking": "Checking...",
        "latest": "Up to date ✓",
        "update_available": "New Version Available!",
        "conn_error": "Connection failed",
        "osd_brightness": "Screen Brightness",
        "osd_volume": "Master Volume",
        "osd_mute": "Muted",
        "osd_boost_on": "Movie & Audio Boost ON",
        "osd_boost_off": "Previous Audio Restored",
        "osd_dark_on": "Dev-C++ Dark Theme Applied",
        "osd_dark_off": "Dev-C++ Original Theme Restored",
        "osd_night_on": "Night Light ON",
        "osd_night_off": "Night Light OFF",
        "osd_reset": "Restored to Defaults",
        "osd_battery": "Battery Saver Mode (50%)",
        "tray_open": "Open / Hide Lumina",
        "tray_boost": "Movie & Boost ⚡",
        "tray_cinema": "Cinema / Night 🌙",
        "tray_devcpp": "Dev-C++ Dark Theme 🌗",
        "devcpp_not_found": "Dev-C++ config file (devcpp.ini) was not found.",
        "devcpp_running_title": "Dev-C++ is Running",
        "devcpp_running_msg": "Dev-C++ is currently open.\n\nPlease close Dev-C++ first so it doesn't overwrite the theme on exit, then click this button again.",
        "muted_label": "Muted",
        "up_to_date": "v{ver} (Latest)",
        "footer": "Lumina v{ver}"
    }
}

def get_resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), relative_path)

def parse_version(ver_str):
    try:
        clean = ver_str.strip().lstrip('vV')
        parts = [int(p) for p in clean.split('.') if p.isdigit()]
        return tuple(parts) if parts else (0,)
    except Exception:
        return (0,)


# --- Win32 Structures & API ---
class RAMP(ctypes.Structure):
    _fields_ = [
        ('Red', (wintypes.WORD * 256)),
        ('Green', (wintypes.WORD * 256)),
        ('Blue', (wintypes.WORD * 256))
    ]

class RECT(ctypes.Structure):
    _fields_ = [
        ('left', wintypes.LONG),
        ('top', wintypes.LONG),
        ('right', wintypes.LONG),
        ('bottom', wintypes.LONG),
    ]

class MONITORINFOEXW(ctypes.Structure):
    _fields_ = [
        ('cbSize', wintypes.DWORD),
        ('rcMonitor', RECT),
        ('rcWork', RECT),
        ('dwFlags', wintypes.DWORD),
        ('szDevice', wintypes.WCHAR * 32)
    ]

class SYSTEM_POWER_STATUS(ctypes.Structure):
    _fields_ = [
        ('ACLineStatus', wintypes.BYTE),
        ('BatteryFlag', wintypes.BYTE),
        ('BatteryLifePercent', wintypes.BYTE),
        ('Reserved1', wintypes.BYTE),
        ('BatteryLifeTime', wintypes.DWORD),
        ('BatteryFullLifeTime', wintypes.DWORD)
    ]

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
kernel32 = ctypes.windll.kernel32
psapi = ctypes.windll.psapi
dwmapi = ctypes.windll.dwmapi

gdi32.CreateDCW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.LPCWSTR, ctypes.c_void_p]
gdi32.CreateDCW.restype = wintypes.HDC
gdi32.DeleteDC.argtypes = [wintypes.HDC]
gdi32.DeleteDC.restype = wintypes.BOOL
gdi32.SetDeviceGammaRamp.argtypes = [wintypes.HDC, ctypes.c_void_p]
gdi32.SetDeviceGammaRamp.restype = wintypes.BOOL
gdi32.GetDeviceGammaRamp.argtypes = [wintypes.HDC, ctypes.c_void_p]
gdi32.GetDeviceGammaRamp.restype = wintypes.BOOL

_reusable_ramp = RAMP()
_check_ramp = RAMP()
_MONITOR_ENUM_PROC = ctypes.WINFUNCTYPE(
    ctypes.c_bool, wintypes.HMONITOR, wintypes.HDC, ctypes.POINTER(RECT), wintypes.LPARAM
)

def get_dpi_scale():
    """Windows 11 sistem ölçek faktörünü döndürür (1.0 = %100, 1.25 = %125, 1.5 = %150)."""
    try:
        dpi = user32.GetDpiForSystem()
        if dpi and dpi >= 96:
            return dpi / 96.0
    except Exception:
        pass
    return 1.0

def get_monitor_devices():
    r"""Tüm bağlı monitörlerin Win32 cihaz adlarını (\\.\DISPLAY1, \\.\DISPLAY2, ...) döndürür."""
    devices = []
    def _cb(hMonitor, hdcMonitor, lprcMonitor, dwData):
        mi = MONITORINFOEXW()
        mi.cbSize = ctypes.sizeof(MONITORINFOEXW)
        if user32.GetMonitorInfoW(hMonitor, ctypes.byref(mi)):
            # Ana monitör her zaman listenin başında olsun (MONITORINFOF_PRIMARY = 1)
            if mi.dwFlags & 1:
                devices.insert(0, mi.szDevice)
            else:
                devices.append(mi.szDevice)
        return True
    try:
        user32.EnumDisplayMonitors(0, 0, _MONITOR_ENUM_PROC(_cb), 0)
    except Exception:
        pass
    return devices if devices else [r"\\.\DISPLAY1"]

def _build_gamma_ramp(brightness_percent, warm_tint_percent=0):
    if brightness_percent >= 100 and warm_tint_percent <= 0:
        for i in range(256):
            val = min(65535, i * 257)
            _reusable_ramp.Red[i] = val
            _reusable_ramp.Green[i] = val
            _reusable_ramp.Blue[i] = val
        return _reusable_ramp

    b_factor = max(0.20, min(1.0, brightness_percent / 100.0))
    warm_factor = max(0.0, min(0.50, warm_tint_percent / 100.0))

    red_factor = b_factor
    green_factor = b_factor * (1.0 - (warm_factor * 0.25))
    blue_factor = b_factor * (1.0 - warm_factor)

    for i in range(256):
        base = i * 257
        _reusable_ramp.Red[i] = min(65535, int(base * red_factor))
        _reusable_ramp.Green[i] = min(65535, int(base * green_factor))
        _reusable_ramp.Blue[i] = min(65535, int(base * blue_factor))
    return _reusable_ramp

def apply_gamma_to_device(device_name, brightness_percent, warm_tint_percent=0):
    """Belirli bir monitöre (örn. \\.\\DISPLAY2) bağımsız parlaklık & gece ışığı uygular."""
    ramp = _build_gamma_ramp(brightness_percent, warm_tint_percent)
    hdc = gdi32.CreateDCW("DISPLAY", device_name, None, None)
    if hdc:
        try:
            if gdi32.SetDeviceGammaRamp(hdc, ctypes.byref(ramp)):
                return True
        finally:
            gdi32.DeleteDC(hdc)

    # Fallback: birincil DC
    hdc_fb = user32.GetDC(0)
    if hdc_fb:
        try:
            return bool(gdi32.SetDeviceGammaRamp(hdc_fb, ctypes.byref(ramp)))
        finally:
            user32.ReleaseDC(0, hdc_fb)
    return False

def apply_gamma(brightness_percent, warm_tint_percent=0):
    """Aynı parlaklık ve gece ışığını bağlı tüm monitörlere uygular."""
    for dev in get_monitor_devices():
        apply_gamma_to_device(dev, brightness_percent, warm_tint_percent)

def restore_to_factory_defaults():
    """Standart 1:1 lineer fabrika gamma rampasını tüm monitörlere uygular."""
    apply_gamma(100, 0)

def check_device_gamma_drifted(device_name, brightness_percent, warm_tint_percent):
    """
    Belirli monitörün GPU gamma tablosu uyku/kilit ekranı/oyun sonrası sıfırlandıysa algılar.
    """
    if brightness_percent >= 100 and warm_tint_percent <= 0:
        return False
    b_factor = max(0.20, min(1.0, brightness_percent / 100.0))
    warm_factor = max(0.0, min(0.50, warm_tint_percent / 100.0))
    expected_r = min(65535, int(128 * 257 * b_factor))
    expected_b = min(65535, int(128 * 257 * b_factor * (1.0 - warm_factor)))

    hdc = gdi32.CreateDCW("DISPLAY", device_name, None, None)
    if hdc:
        try:
            if gdi32.GetDeviceGammaRamp(hdc, ctypes.byref(_check_ramp)):
                dr = abs(int(_check_ramp.Red[128]) - expected_r)
                db = abs(int(_check_ramp.Blue[128]) - expected_b)
                return dr > 300 or db > 300
        except Exception:
            pass
        finally:
            gdi32.DeleteDC(hdc)
    return False

def trim_memory():
    try:
        gc.collect()
        current_process = kernel32.GetCurrentProcess()
        psapi.EmptyWorkingSet(current_process)
    except Exception:
        pass

def get_work_area():
    rect = RECT()
    user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(rect), 0)
    return rect.left, rect.top, rect.right, rect.bottom

def get_battery_status():
    try:
        status = SYSTEM_POWER_STATUS()
        if kernel32.GetSystemPowerStatus(ctypes.byref(status)):
            return status.ACLineStatus, status.BatteryLifePercent
    except Exception:
        pass
    return 255, 100

def is_startup_enabled():
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_RUN_KEY, 0, winreg.KEY_READ)
        winreg.QueryValueEx(key, APP_NAME)
        winreg.CloseKey(key)
        return True
    except Exception:
        return False

def set_startup(enabled):
    """Windows başlangıcında sessizce tepside (--minimized) başlamak üzere kayıt ekler."""
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_RUN_KEY, 0, winreg.KEY_SET_VALUE)
        if enabled:
            exe_path = sys.executable if getattr(sys, 'frozen', False) else os.path.abspath(__file__)
            winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, f'"{exe_path}" --minimized')
        else:
            try:
                winreg.DeleteValue(key, APP_NAME)
            except FileNotFoundError:
                pass
        winreg.CloseKey(key)
        return True
    except Exception:
        return False

def apply_fluent_window_style(tk_window):
    """Windows 11 Donanımsal DWM Köşe Yuvarlama & Karanlık Tema Kenarlığı"""
    try:
        tk_window.update_idletasks()
        hwnd = user32.GetAncestor(tk_window.winfo_id(), 3)
        if hwnd:
            c_round = ctypes.c_int(2)
            dwmapi.DwmSetWindowAttribute(hwnd, 33, ctypes.byref(c_round), 4)
            c_dark = ctypes.c_int(1)
            dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(c_dark), 4)
            c_border = ctypes.c_int(0x383030)
            dwmapi.DwmSetWindowAttribute(hwnd, 34, ctypes.byref(c_border), 4)
    except Exception:
        pass

def apply_dark_titlebars_to_legacy_windows():
    """Açık Win32 pencerelerinin (Dev-C++ vb.) başlık çubuğunu Windows 11 koyu temasına geçirir."""
    try:
        def enum_cb(hwnd, lParam):
            if user32.IsWindowVisible(hwnd) and user32.GetWindowTextLengthW(hwnd) > 0:
                c_dark = ctypes.c_int(1)
                dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(c_dark), 4)
            return True
        WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
        user32.EnumWindows(WNDENUMPROC(enum_cb), 0)
    except Exception:
        pass


# --- Gerçek Dev-C++ Koyu Tema Yöneticisi (VS Code / Obsidian) ---
class DevCppThemeManager:
    DARK_SYNTAX = {
        "Assembler": "$00AADCDC, $001E1E1E, 0, 0, 0",
        "Character": "$007891CE, $001E1E1E, 0, 0, 0",
        "Comment": "$0055996A, $001E1E1E, 0, 1, 0",
        "Float": "$00A8CEB5, $001E1E1E, 0, 0, 0",
        "Hexadecimal": "$00A8CEB5, $001E1E1E, 0, 0, 0",
        "Identifier": "$00E0E0E0, $001E1E1E, 0, 0, 0",
        "Illegal Char": "$004747F4, $001E1E1E, 0, 0, 0",
        "Number": "$00A8CEB5, $001E1E1E, 0, 0, 0",
        "Octal": "$00A8CEB5, $001E1E1E, 0, 0, 0",
        "Preprocessor": "$00C086C5, $001E1E1E, 0, 0, 0",
        "Reserved Word": "$00D69C56, $001E1E1E, 1, 0, 0",
        "Space": "$00E0E0E0, $001E1E1E, 0, 0, 0",
        "String": "$007891CE, $001E1E1E, 0, 0, 0",
        "Symbol": "$00C4CB80, $001E1E1E, 0, 0, 0",
        "Breakpoints": "$00FFFFFF, $003C3CE5",
        "Error line": "$00FFFFFF, $002B2B78",
        "Active breakpoints": "$00FFFFFF, $00CC7A00",
        "Gutter": "$00858585, $00252526",
        "Selected text": "$00FFFFFF, $00784F26",
        "Folding lines": "$00858585, $00252526",
    }

    DARK_EDITOR = {
        "HighColor": "2894892",
        "MarginColor": "3947580",
    }

    DARK_CODE_COMPLETION = {
        "BackColor": "2434341",
    }

    def __init__(self):
        appdata = os.environ.get('APPDATA', '')
        self.ini_path = os.path.join(appdata, 'Dev-Cpp', 'devcpp.ini')
        self.backup_path = os.path.join(appdata, 'Dev-Cpp', 'devcpp.lumina.bak')

    def exists(self):
        return os.path.exists(self.ini_path)

    def is_devcpp_running(self):
        if HAS_PSUTIL:
            try:
                for p in psutil.process_iter(['name']):
                    name = (p.info.get('name') or '').lower()
                    if name in ('devcpp.exe', 'devcppportable.exe'):
                        return True
            except Exception:
                pass
        return False

    def is_dark_applied(self):
        if not self.exists():
            return False
        try:
            with open(self.ini_path, 'rb') as f:
                content = f.read().decode('latin-1')
            return "$001E1E1E" in content
        except Exception:
            return False

    def apply_dark_theme(self):
        if not self.exists():
            return "not_found"
        if self.is_devcpp_running():
            return "running"

        try:
            if not os.path.exists(self.backup_path):
                shutil.copy2(self.ini_path, self.backup_path)

            with open(self.ini_path, 'rb') as f:
                lines = f.read().decode('latin-1').splitlines(keepends=True)

            out_lines = []
            current_section = ""
            seen_keys = {"Editor.Syntax": set()}

            for line in lines:
                stripped = line.strip()
                if stripped.startswith('[') and stripped.endswith(']'):
                    if current_section == "Editor.Syntax":
                        for k, v in self.DARK_SYNTAX.items():
                            if k not in seen_keys["Editor.Syntax"]:
                                out_lines.append(f"{k}={v}\r\n")
                    current_section = stripped[1:-1]
                    out_lines.append(line)
                    continue

                if '=' in stripped and not stripped.startswith(';'):
                    key = stripped.split('=', 1)[0].strip()
                    eol = "\r\n" if line.endswith("\r\n") else "\n"
                    if current_section == "Editor.Syntax" and key in self.DARK_SYNTAX:
                        out_lines.append(f"{key}={self.DARK_SYNTAX[key]}{eol}")
                        seen_keys["Editor.Syntax"].add(key)
                        continue
                    elif current_section == "Editor" and key in self.DARK_EDITOR:
                        out_lines.append(f"{key}={self.DARK_EDITOR[key]}{eol}")
                        continue
                    elif current_section == "CodeCompletion" and key in self.DARK_CODE_COMPLETION:
                        out_lines.append(f"{key}={self.DARK_CODE_COMPLETION[key]}{eol}")
                        continue

                out_lines.append(line)

            with open(self.ini_path, 'wb') as f:
                f.write("".join(out_lines).encode('latin-1'))

            return "applied"
        except Exception:
            return "error"

    def restore_original_theme(self):
        if not self.exists():
            return "not_found"
        if self.is_devcpp_running():
            return "running"

        try:
            if os.path.exists(self.backup_path):
                shutil.copy2(self.backup_path, self.ini_path)
                return "restored"
            return "not_found"
        except Exception:
            return "error"


# --- Audio Controller (Dinamik Cihaz Değişimi + Oturum Takviyesi) ---
class AudioController:
    CACHE_TTL = 1.2

    def __init__(self):
        self.device = None
        self.vol_endpoint = None
        self._last_refresh = 0.0
        self.saved_session_volumes = {}
        if HAS_AUDIO:
            try:
                comtypes.CoInitialize()
            except Exception:
                pass
        self._get_endpoint(force_refresh=True)

    def _get_endpoint(self, force_refresh=False):
        if not HAS_AUDIO:
            return None
        now = time.monotonic()
        if force_refresh or self.vol_endpoint is None or (now - self._last_refresh) > self.CACHE_TTL:
            try:
                self.device = AudioUtilities.GetSpeakers()
                self.vol_endpoint = self.device.EndpointVolume if self.device else None
                self._last_refresh = now
            except Exception:
                self.vol_endpoint = None
        return self.vol_endpoint

    def get_volume(self, force_refresh=False):
        for attempt in range(2):
            ep = self._get_endpoint(force_refresh=(force_refresh or attempt == 1))
            if not ep:
                continue
            try:
                scalar = ep.GetMasterVolumeLevelScalar()
                return int(round(scalar * 100))
            except Exception:
                self.vol_endpoint = None
        return 50

    def set_volume(self, percent, force_refresh=False):
        for attempt in range(2):
            ep = self._get_endpoint(force_refresh=(force_refresh or attempt == 1))
            if not ep:
                continue
            try:
                scalar = max(0.0, min(1.0, percent / 100.0))
                ep.SetMasterVolumeLevelScalar(scalar, None)
                if percent > 0 and ep.GetMute():
                    ep.SetMute(False, None)
                return True
            except Exception:
                self.vol_endpoint = None
        return False

    def is_muted(self, force_refresh=False):
        for attempt in range(2):
            ep = self._get_endpoint(force_refresh=(force_refresh or attempt == 1))
            if not ep:
                continue
            try:
                return bool(ep.GetMute())
            except Exception:
                self.vol_endpoint = None
        return False

    def toggle_mute(self):
        for attempt in range(2):
            ep = self._get_endpoint(force_refresh=True)
            if not ep:
                continue
            try:
                muted = not bool(ep.GetMute())
                ep.SetMute(muted, None)
                return muted
            except Exception:
                self.vol_endpoint = None
        return False

    def boost_all_sessions(self):
        if not HAS_AUDIO:
            return
        self.saved_session_volumes.clear()
        try:
            for s in AudioUtilities.GetAllSessions():
                if s.Process:
                    pid = s.Process.pid
                    vol_ctrl = s.SimpleAudioVolume
                    prev_vol = vol_ctrl.GetMasterVolume()
                    prev_mute = vol_ctrl.GetMute()
                    self.saved_session_volumes[pid] = (prev_vol, prev_mute)
                    if prev_vol < 1.0:
                        vol_ctrl.SetMasterVolume(1.0, None)
                    if prev_mute:
                        vol_ctrl.SetMute(False, None)
        except Exception:
            pass

    def restore_sessions(self):
        if not HAS_AUDIO or not self.saved_session_volumes:
            return
        try:
            for s in AudioUtilities.GetAllSessions():
                if s.Process and s.Process.pid in self.saved_session_volumes:
                    prev_vol, prev_mute = self.saved_session_volumes[s.Process.pid]
                    s.SimpleAudioVolume.SetMasterVolume(prev_vol, None)
                    s.SimpleAudioVolume.SetMute(prev_mute, None)
        except Exception:
            pass
        finally:
            self.saved_session_volumes.clear()


# --- Windows 11 Birebir Ses / Parlaklık Barı (DPI Uyumlu Canvas Slider) ---
class Windows11Bar(tk.Canvas):
    def __init__(self, parent, min_val=0, max_val=100, initial=50,
                 accent_color='#00e5ff', bg_color='#25252e',
                 command=None, dpi_scale=1.0, **kwargs):
        self.dpi_scale = dpi_scale
        height = max(24, int(round(26 * dpi_scale)))
        super().__init__(parent, width=10, height=height, bg=bg_color, bd=0,
                         highlightthickness=0, cursor="hand2", **kwargs)
        self.min_val = min_val
        self.max_val = max_val
        self.val = initial
        self.accent_color = accent_color
        self.track_gray = '#757575'
        self.bg_color = bg_color
        self.command = command
        self.is_dragging = False
        self.is_hovered = False

        self.bind("<Configure>", lambda e: self.draw())
        self.bind("<Button-1>", self._on_press)
        self.bind("<B1-Motion>", self._on_drag)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<MouseWheel>", self._on_wheel)

    def set(self, val):
        self.val = max(self.min_val, min(self.max_val, int(val)))
        self.draw()

    def get(self):
        return self.val

    def draw(self):
        self.delete("all")
        w = self.winfo_width()
        h = self.winfo_height()
        if w < 24:
            return

        s = self.dpi_scale
        pad_x = max(10, int(round(10 * s)))
        cy = h // 2
        track_h = max(4, int(round(4 * s)))
        track_w = w - (2 * pad_x)

        ratio = (self.val - self.min_val) / max(1, (self.max_val - self.min_val))
        ratio = max(0.0, min(1.0, ratio))
        thumb_x = pad_x + int(ratio * track_w)

        self.create_line(pad_x, cy, pad_x + track_w, cy, fill=self.track_gray, width=track_h, capstyle='round')

        if thumb_x > pad_x:
            self.create_line(pad_x, cy, thumb_x, cy, fill=self.accent_color, width=track_h, capstyle='round')

        halo_r = int(round((10 if (self.is_hovered or self.is_dragging) else 9) * s))
        self.create_oval(thumb_x - halo_r, cy - halo_r, thumb_x + halo_r, cy + halo_r,
                         fill='#2e2e36', outline='#40404c' if (self.is_hovered or self.is_dragging) else '')

        core_r = int(round(6 * s))
        self.create_oval(thumb_x - core_r, cy - core_r, thumb_x + core_r, cy + core_r,
                         fill=self.accent_color, outline='')

    def _update_from_x(self, x):
        pad_x = max(10, int(round(10 * self.dpi_scale)))
        track_w = self.winfo_width() - (2 * pad_x)
        if track_w <= 0:
            return
        ratio = (x - pad_x) / track_w
        ratio = max(0.0, min(1.0, ratio))
        new_val = int(round(self.min_val + ratio * (self.max_val - self.min_val)))
        if new_val != self.val:
            self.val = new_val
            self.draw()
            if self.command:
                self.command(self.val)

    def _on_press(self, event):
        self.is_dragging = True
        self._update_from_x(event.x)

    def _on_drag(self, event):
        if self.is_dragging:
            self._update_from_x(event.x)

    def _on_release(self, event):
        self.is_dragging = False
        self.draw()

    def _on_enter(self, event):
        self.is_hovered = True
        self.draw()

    def _on_leave(self, event):
        self.is_hovered = False
        self.draw()

    def _on_wheel(self, event):
        delta = 2 if event.delta > 0 else -2
        new_val = max(self.min_val, min(self.max_val, self.val + delta))
        if new_val != self.val:
            self.val = new_val
            self.draw()
            if self.command:
                self.command(self.val)
        return "break"


# --- Windows 11 Pill Buton ---
class FluentPill(tk.Frame):
    def __init__(self, parent, text, icon_str="", command=None,
                 bg='#23232b', hover_bg='#2e2e38', active_bg='#0078d4',
                 fg='#e4e4e7', hover_fg='#ffffff', active_fg='#ffffff',
                 border_color='#323240', font_size=8, is_active=False, **kwargs):
        super().__init__(parent, bg=border_color, padx=1, pady=1, **kwargs)
        self.command = command
        self.bg_color = bg
        self.hover_bg = hover_bg
        self.active_bg = active_bg
        self.fg_color = fg
        self.hover_fg = hover_fg
        self.active_fg = active_fg
        self.border_color = border_color
        self.font_size = font_size
        self.is_active = is_active

        cur_bg = self.active_bg if self.is_active else self.bg_color
        cur_fg = self.active_fg if self.is_active else self.fg_color

        self.inner = tk.Frame(self, bg=cur_bg, cursor="hand2")
        self.inner.pack(fill='both', expand=True)

        self.icon_lbl = None
        if icon_str:
            self.icon_lbl = tk.Label(
                self.inner, text=icon_str,
                font=("Segoe UI Emoji", 9),
                fg=cur_fg, bg=cur_bg, cursor="hand2"
            )
            self.icon_lbl.pack(side='left', padx=(6, 2), pady=3)

        self.text_lbl = tk.Label(
            self.inner, text=text,
            font=("Segoe UI Variable Text", self.font_size, "bold" if self.is_active else "normal"),
            fg=cur_fg, bg=cur_bg, cursor="hand2"
        )
        self.text_lbl.pack(side='left', padx=(2 if icon_str else 8, 8), pady=3)

        for w in (self, self.inner, self.text_lbl) + ((self.icon_lbl,) if self.icon_lbl else ()):
            w.bind("<Enter>", self._on_enter)
            w.bind("<Leave>", self._on_leave)
            w.bind("<Button-1>", self._on_press)
            w.bind("<ButtonRelease-1>", self._on_release)

    def set_active(self, active):
        self.is_active = active
        cur_bg = self.active_bg if self.is_active else self.bg_color
        cur_fg = self.active_fg if self.is_active else self.fg_color
        self.inner.config(bg=cur_bg)
        self.text_lbl.config(
            bg=cur_bg, fg=cur_fg,
            font=("Segoe UI Variable Text", self.font_size, "bold" if active else "normal")
        )
        if self.icon_lbl:
            self.icon_lbl.config(bg=cur_bg, fg=cur_fg)

    def set_text(self, text):
        self.text_lbl.config(text=text)

    def _on_enter(self, e):
        if not self.is_active:
            self.inner.config(bg=self.hover_bg)
            self.text_lbl.config(bg=self.hover_bg, fg=self.hover_fg)
            if self.icon_lbl:
                self.icon_lbl.config(bg=self.hover_bg, fg=self.hover_fg)

    def _on_leave(self, e):
        if not self.is_active:
            self.inner.config(bg=self.bg_color)
            self.text_lbl.config(bg=self.bg_color, fg=self.fg_color)
            if self.icon_lbl:
                self.icon_lbl.config(bg=self.bg_color, fg=self.fg_color)

    def _on_press(self, e):
        target_bg = self.active_bg if self.is_active else '#353544'
        self.inner.config(bg=target_bg)
        self.text_lbl.config(bg=target_bg)
        if self.icon_lbl:
            self.icon_lbl.config(bg=target_bg)

    def _on_release(self, e):
        self._on_enter(e)
        if self.command:
            self.command()


# --- Windows 11 Modern OSD ---
class Windows11OSD:
    def __init__(self, master, dpi_scale=1.0):
        self.dpi_scale = dpi_scale
        self.window = tk.Toplevel(master)
        self.window.overrideredirect(True)
        self.window.attributes('-topmost', True)
        self.window.attributes('-alpha', 0.96)
        self.window.configure(bg='#1c1c22')
        self.window.withdraw()

        self.width = int(round(256 * dpi_scale))
        self.height = int(round(52 * dpi_scale))
        self.hide_timer = None

        border = tk.Frame(self.window, bg='#30303c', padx=1, pady=1)
        border.pack(fill='both', expand=True)

        card = tk.Frame(border, bg='#1c1c22', padx=int(round(12 * dpi_scale)), pady=int(round(6 * dpi_scale)))
        card.pack(fill='both', expand=True)

        top_row = tk.Frame(card, bg='#1c1c22')
        top_row.pack(fill='x')

        self.icon_lbl = tk.Label(top_row, text="☀️", font=("Segoe UI Emoji", 10), fg='#00e5ff', bg='#1c1c22')
        self.icon_lbl.pack(side='left')

        self.text_lbl = tk.Label(top_row, text="Parlaklık", font=("Segoe UI Variable Text", 9, "bold"), fg='#ffffff', bg='#1c1c22')
        self.text_lbl.pack(side='left', padx=(6, 0))

        self.val_lbl = tk.Label(top_row, text="%100", font=("Segoe UI Variable Text", 8, "bold"), fg='#00e5ff', bg='#1c1c22')
        self.val_lbl.pack(side='right')

        bar_h = max(4, int(round(4 * dpi_scale)))
        self.bar_bg = tk.Frame(card, bg='#33333f', height=bar_h)
        self.bar_bg.pack(fill='x', pady=(5, 0))
        self.bar_bg.pack_propagate(False)

        self.bar_fill = tk.Frame(self.bar_bg, bg='#00e5ff', width=200, height=bar_h)
        self.bar_fill.place(x=0, y=0, relheight=1.0)

        apply_fluent_window_style(self.window)

    def show(self, text, val_percent, icon="☀️", bar_color="#00e5ff"):
        left, _, right, bottom = get_work_area()
        x = left + ((right - left - self.width) // 2)
        y = bottom - self.height - int(round(36 * self.dpi_scale))

        self.window.geometry(f"{self.width}x{self.height}+{x}+{y}")
        self.text_lbl.config(text=text)
        self.val_lbl.config(text=f"%{val_percent}" if val_percent is not None else "")
        self.icon_lbl.config(text=icon)
        self.bar_fill.config(bg=bar_color)

        rel_w = max(0.04, min(1.0, (val_percent if val_percent is not None else 100) / 100.0))
        self.bar_fill.place(x=0, y=0, relwidth=rel_w, relheight=1.0)

        self.window.deiconify()
        self.window.lift()

        if self.hide_timer:
            self.window.after_cancel(self.hide_timer)
        self.hide_timer = self.window.after(1400, self.window.withdraw)


# --- Zero-CPU Event-Driven Win32 Hotkey Engine (RegisterHotKey) ---
class Win32HotkeyManager:
    WM_HOTKEY = 0x0312
    WM_RELOAD = 0x0400 + 10
    WM_QUIT_LOOP = 0x0400 + 11

    MOD_ALT = 0x0001
    MOD_CONTROL = 0x0002
    MOD_SHIFT = 0x0004
    MOD_NOREPEAT = 0x4000

    HK_BRIGHT_UP = 1
    HK_BRIGHT_DOWN = 2
    HK_VOL_UP = 3
    HK_VOL_DOWN = 4
    HK_BOOST = 5
    HK_MUTE = 6
    HK_NIGHT = 7

    def __init__(self, get_modifier_fn, callback_fn):
        self.get_modifier_fn = get_modifier_fn
        self.callback_fn = callback_fn
        self.thread_id = None
        self.registered_ids = []
        self._thread = threading.Thread(target=self._run, daemon=True)

    def start(self):
        self._thread.start()

    def reload_hotkeys(self):
        if self.thread_id:
            user32.PostThreadMessageW(self.thread_id, self.WM_RELOAD, 0, 0)

    def stop(self):
        if self.thread_id:
            user32.PostThreadMessageW(self.thread_id, self.WM_QUIT_LOOP, 0, 0)

    def _get_mod_flags(self):
        mod = self.get_modifier_fn()
        if mod == "ctrl_shift":
            return self.MOD_CONTROL | self.MOD_SHIFT
        elif mod == "alt_shift":
            return self.MOD_ALT | self.MOD_SHIFT
        return self.MOD_CONTROL | self.MOD_ALT

    def _unregister_all(self):
        for hk_id in self.registered_ids:
            try:
                user32.UnregisterHotKey(None, hk_id)
            except Exception:
                pass
        self.registered_ids.clear()

    def _register_all(self):
        self._unregister_all()
        base_mod = self._get_mod_flags()
        bindings = [
            (self.HK_BRIGHT_UP, base_mod, 0x26),
            (self.HK_BRIGHT_DOWN, base_mod, 0x28),
            (self.HK_VOL_UP, base_mod, 0x27),
            (self.HK_VOL_DOWN, base_mod, 0x25),
            (self.HK_BOOST, base_mod | self.MOD_NOREPEAT, 0x42),
            (self.HK_MUTE, base_mod | self.MOD_NOREPEAT, 0x4D),
            (self.HK_NIGHT, base_mod | self.MOD_NOREPEAT, 0x4E),
        ]
        for hk_id, mod_flags, vk in bindings:
            if user32.RegisterHotKey(None, hk_id, mod_flags, vk):
                self.registered_ids.append(hk_id)

    def _run(self):
        self.thread_id = kernel32.GetCurrentThreadId()
        msg = wintypes.MSG()
        user32.PeekMessageW(ctypes.byref(msg), None, 0, 0, 0)
        self._register_all()

        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            if msg.message == self.WM_HOTKEY:
                self.callback_fn(int(msg.wParam))
            elif msg.message == self.WM_RELOAD:
                self._register_all()
            elif msg.message == self.WM_QUIT_LOOP:
                break

        self._unregister_all()


# --- Lumina v5.0 Production Ana Uygulama (Monitör Bazlı Bağımsız Parlaklık) ---
class LuminaApp:
    def __init__(self, root, wakeup_event=None, start_minimized=False, override_monitors=None):
        self.root = root
        self.wakeup_event = wakeup_event
        self.dpi_scale = get_dpi_scale()
        self.is_visible = False
        self._last_hide_time = 0.0
        self._last_schedule_state = None
        self._save_timer = None

        # Çoklu monitör durumu (her monitör kendi parlaklık değerini bağımsız tutar)
        self._override_monitors = override_monitors
        self.monitor_devices = list(override_monitors) if override_monitors else get_monitor_devices()
        self.current_brightness = 100
        self.monitor_brightness = {dev: 100 for dev in self.monitor_devices}
        self.monitor_widgets = {}  # dev -> (slider, badge)
        self.warm_tint = 0
        self.active_tab = "display"

        # Audio & Dev-C++ Theme Controllers
        self.audio = AudioController()
        self.current_volume = self.audio.get_volume(force_refresh=True)
        self.devcpp_theme = DevCppThemeManager()

        # Boost öncesi durum belleği
        self.boost_active = False
        self._pre_boost_state = None

        # Config state
        self.lang = "tr"
        self.hotkey_mod = "ctrl_alt"
        self.schedule_enabled = False
        self.battery_saver_enabled = True
        self.dark_titlebars_enabled = True
        self.hotkeys_enabled = True
        self.last_battery_state = 1

        # Windows 11 Dark Acrylic / Mica Theme Colors
        self.c_bg = '#1a1a20'
        self.c_row = '#25252e'
        self.c_row_border = '#33333f'
        self.c_border = '#2e2e38'
        self.c_cyan = '#00e5ff'
        self.c_amber = '#fbbf24'
        self.c_text_p = '#ffffff'
        self.c_text_s = '#94a3b8'

        self.root.overrideredirect(True)
        self.root.attributes('-topmost', True)
        self.root.configure(bg=self.c_bg)

        ico_path = get_resource_path("app_icon.ico")
        if os.path.exists(ico_path):
            try:
                self.root.iconbitmap(ico_path)
            except Exception:
                pass

        self.load_config()
        self._sync_monitor_dict()
        self._recalc_window_size()
        self.load_icons()
        self.setup_ui()
        self.setup_events()

        apply_fluent_window_style(self.root)

        self.osd = Windows11OSD(self.root, dpi_scale=self.dpi_scale)
        self.root.withdraw()

        self.setup_tray()

        # Zero-CPU Event-Driven Hotkeys
        self.hotkey_mgr = Win32HotkeyManager(
            get_modifier_fn=lambda: self.hotkey_mod,
            callback_fn=self._on_hotkey_signal
        )
        self.hotkey_mgr.start()

        # Tek örnek uyandırma dinleyicisi
        if self.wakeup_event:
            threading.Thread(target=self._wakeup_listener_thread, daemon=True).start()

        # Arka plan kontrolleri
        self.root.after(4000, self.gamma_watchdog)
        self.root.after(3000, self.background_checks)
        self.root.after(500, trim_memory)

        if self.dark_titlebars_enabled:
            self.root.after(1000, apply_dark_titlebars_to_legacy_windows)

        if not start_minimized:
            self.root.after(120, self.show_popup)

    def _sync_monitor_dict(self):
        for dev in self.monitor_devices:
            if dev not in self.monitor_brightness:
                self.monitor_brightness[dev] = self.current_brightness

    def _recalc_window_size(self):
        """Bağlı monitör sayısına göre pencere yüksekliğini otomatik hesaplar (0 ölü boşluk)."""
        extra_monitors = max(0, len(self.monitor_devices) - 1)
        base_h = 348 + (extra_monitors * 40)
        self.width = int(round(344 * self.dpi_scale))
        self.height = int(round(base_h * self.dpi_scale))

    def _wakeup_listener_thread(self):
        INFINITE = 0xFFFFFFFF
        while True:
            res = kernel32.WaitForSingleObject(self.wakeup_event, INFINITE)
            if res == 0:
                try:
                    self.root.after(0, self.show_popup)
                except Exception:
                    break
            else:
                break

    def t(self, key):
        return STRINGS.get(self.lang, STRINGS["tr"]).get(key, key)

    def get_mod_display_name(self):
        names = {
            "ctrl_alt": "Ctrl + Alt",
            "ctrl_shift": "Ctrl + Shift",
            "alt_shift": "Alt + Shift"
        }
        return names.get(self.hotkey_mod, "Ctrl + Alt")

    def load_config(self):
        try:
            if os.path.exists(CONFIG_FILE):
                with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                    cfg = json.load(f)
                    self.current_brightness = cfg.get('brightness', 100)
                    saved_mons = cfg.get('monitor_brightness', {})
                    if isinstance(saved_mons, dict):
                        for k, v in saved_mons.items():
                            try:
                                self.monitor_brightness[k] = max(20, min(100, int(v)))
                            except Exception:
                                pass
                    self.warm_tint = cfg.get('warm_tint', 0)
                    self.lang = cfg.get('language', 'tr')
                    self.hotkey_mod = cfg.get('hotkey_modifier', 'ctrl_alt')
                    self.schedule_enabled = cfg.get('schedule_enabled', False)
                    self.battery_saver_enabled = cfg.get('battery_saver_enabled', True)
                    self.dark_titlebars_enabled = cfg.get('dark_titlebars_enabled', True)
                    self.hotkeys_enabled = cfg.get('hotkeys_enabled', True)
        except Exception:
            pass

    def schedule_save_config(self):
        if self._save_timer:
            try:
                self.root.after_cancel(self._save_timer)
            except Exception:
                pass
        self._save_timer = self.root.after(400, self.save_config)

    def save_config(self):
        self._save_timer = None
        try:
            cfg = {
                'brightness': self.current_brightness,
                'monitor_brightness': self.monitor_brightness,
                'warm_tint': self.warm_tint,
                'language': self.lang,
                'hotkey_modifier': self.hotkey_mod,
                'schedule_enabled': self.schedule_enabled,
                'battery_saver_enabled': self.battery_saver_enabled,
                'dark_titlebars_enabled': self.dark_titlebars_enabled,
                'hotkeys_enabled': self.hotkeys_enabled
            }
            with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(cfg, f)
        except Exception:
            pass

    def load_icons(self):
        logo_path = get_resource_path("logo.png")
        sz = max(18, int(round(18 * self.dpi_scale)))
        if os.path.exists(logo_path):
            try:
                im = Image.open(logo_path).resize((sz, sz), Image.Resampling.LANCZOS)
                self.logo_img = ImageTk.PhotoImage(im)
            except Exception:
                self.logo_img = None
        else:
            self.logo_img = None

    def setup_ui(self):
        pad = int(round(12 * self.dpi_scale))
        self.outer_border = tk.Frame(self.root, bg=self.c_border, padx=1, pady=1)
        self.outer_border.pack(fill='both', expand=True)

        self.main_container = tk.Frame(self.outer_border, bg=self.c_bg, padx=pad, pady=int(round(10 * self.dpi_scale)))
        self.main_container.pack(fill='both', expand=True)

        # 1. Başlık ve Sekmeler
        header = tk.Frame(self.main_container, bg=self.c_bg)
        header.pack(fill='x', pady=(0, 6))

        h_left = tk.Frame(header, bg=self.c_bg)
        h_left.pack(side='left')

        if self.logo_img:
            lbl_logo = tk.Label(h_left, image=self.logo_img, bg=self.c_bg)
            lbl_logo.pack(side='left', padx=(0, 6))

        title_lbl = tk.Label(
            h_left, text=APP_NAME,
            font=("Segoe UI Variable Display", 11, "bold"),
            fg=self.c_text_p, bg=self.c_bg
        )
        title_lbl.pack(side='left')

        tab_box = tk.Frame(header, bg='#141419', padx=2, pady=2, highlightthickness=1, highlightbackground='#2c2c36')
        tab_box.pack(side='right')

        self.tab_ctrl_btn = tk.Label(
            tab_box, text=f"🎛️ {self.t('tab_display')}",
            font=("Segoe UI Variable Text", 8, "bold"),
            fg='#ffffff', bg='#272734', padx=8, pady=2, cursor="hand2"
        )
        self.tab_ctrl_btn.pack(side='left')
        self.tab_ctrl_btn.bind("<Button-1>", lambda e: self.switch_tab("display"))

        self.tab_sett_btn = tk.Label(
            tab_box, text=f"⚙️ {self.t('tab_settings')}",
            font=("Segoe UI Variable Text", 8),
            fg=self.c_text_s, bg='#141419', padx=8, pady=2, cursor="hand2"
        )
        self.tab_sett_btn.pack(side='left')
        self.tab_sett_btn.bind("<Button-1>", lambda e: self.switch_tab("settings"))

        # 2. İçerik Alanı
        self.content_frame = tk.Frame(self.main_container, bg=self.c_bg)
        self.content_frame.pack(fill='both', expand=True)

        self.build_display_tab()
        self.build_settings_tab()
        self.switch_tab("display")

        # 3. Alt Eylem Çubuğu
        bottom_bar = tk.Frame(self.main_container, bg=self.c_bg)
        bottom_bar.pack(side='bottom', fill='x', pady=(4, 0))

        self.footer_lbl = tk.Label(
            bottom_bar, text=self.t("footer").format(ver=APP_VERSION),
            font=("Segoe UI", 7), fg='#64748b', bg=self.c_bg
        )
        self.footer_lbl.pack(side='left')

        b_actions = tk.Frame(bottom_bar, bg=self.c_bg)
        b_actions.pack(side='right')

        self.btn_rst = FluentPill(
            b_actions, text=self.t("btn_reset"), icon_str="⟲",
            command=self.reset_all, bg='#24242e', hover_bg='#2f2f3d',
            fg='#00e5ff', font_size=8
        )
        self.btn_rst.pack(side='left', padx=(0, 4))

        self.btn_q = FluentPill(
            b_actions, text=self.t("btn_quit"), icon_str="⏻",
            command=self.quit_app, bg='#24242e', hover_bg='#4a1d24',
            fg='#fca5a5', font_size=8
        )
        self.btn_q.pack(side='left')

    def _rebuild_monitor_rows(self):
        """
        1 monitör bağlıysa tek temiz güneş barı, 2+ monitör bağlıysa her monitör için
        bağımsız parlaklık barı (☀️1, ☀️2, ...) oluşturur.
        """
        for child in self.monitors_container.winfo_children():
            child.destroy()
        self.monitor_widgets.clear()

        multi = len(self.monitor_devices) > 1
        for idx, dev in enumerate(self.monitor_devices, start=1):
            b_val = self.monitor_brightness.get(dev, self.current_brightness)
            row = tk.Frame(
                self.monitors_container, bg=self.c_row, padx=8, pady=4,
                highlightthickness=1, highlightbackground=self.c_row_border
            )
            row.pack(fill='x', pady=2)

            if multi:
                lbl_txt = f"☀️{idx}"
                lbl_w = 3
            else:
                lbl_txt = "☀️"
                lbl_w = 2

            tk.Label(
                row, text=lbl_txt, font=("Segoe UI Emoji", 10 if not multi else 9),
                fg='#fbbf24', bg=self.c_row, width=lbl_w
            ).pack(side='left', padx=(0, 4))

            badge = tk.Label(
                row, text=f"%{b_val}", font=("Segoe UI Variable Text", 8, "bold"),
                fg=self.c_cyan, bg=self.c_row, width=5, anchor='e'
            )
            badge.pack(side='right')

            slider = Windows11Bar(
                row, min_val=20, max_val=100, initial=b_val,
                accent_color=self.c_cyan, bg_color=self.c_row,
                command=lambda val, d=dev: self.on_monitor_slider_change(d, val),
                dpi_scale=self.dpi_scale
            )
            slider.pack(side='left', fill='x', expand=True)

            self.monitor_widgets[dev] = (slider, badge)

    def build_display_tab(self):
        self.frame_display = tk.Frame(self.content_frame, bg=self.c_bg)

        p_row1 = tk.Frame(self.frame_display, bg=self.c_bg)
        p_row1.pack(fill='x', pady=(0, 2))

        self.p_cinema = FluentPill(
            p_row1, text=self.t("p_cinema"), icon_str="🌙",
            command=lambda: self.set_preset(30, 25, 75, "cinema"), font_size=8
        )
        self.p_cinema.pack(side='left', fill='x', expand=True, padx=(0, 2))

        self.p_office = FluentPill(
            p_row1, text=self.t("p_office"), icon_str="💼",
            command=lambda: self.set_preset(60, 10, 50, "office"), font_size=8
        )
        self.p_office.pack(side='left', fill='x', expand=True, padx=(2, 0))

        p_row2 = tk.Frame(self.frame_display, bg=self.c_bg)
        p_row2.pack(fill='x', pady=(0, 5))

        self.p_boost = FluentPill(
            p_row2, text=self.t("p_boost"), icon_str="⚡",
            command=self.apply_boost_mode, font_size=8, is_active=False
        )
        self.p_boost.pack(side='left', fill='x', expand=True, padx=(0, 2))

        self.p_dark = FluentPill(
            p_row2, text=self.t("p_dark_mode"), icon_str="🌗",
            command=self.toggle_devcpp_dark, font_size=8,
            is_active=self.devcpp_theme.is_dark_applied()
        )
        self.p_dark.pack(side='left', fill='x', expand=True, padx=(2, 0))

        # --- 1. MONİTÖR BAZLI PARLAKLIK BARLARI ---
        self.monitors_container = tk.Frame(self.frame_display, bg=self.c_bg)
        self.monitors_container.pack(fill='x')
        self._rebuild_monitor_rows()

        # --- 2. SİSTEM SESİ BARI ---
        row_v = tk.Frame(self.frame_display, bg=self.c_row, padx=8, pady=4, highlightthickness=1, highlightbackground=self.c_row_border)
        row_v.pack(fill='x', pady=2)

        self.icon_v_lbl = tk.Label(row_v, text="🔊", font=("Segoe UI Emoji", 10), fg=self.c_cyan, bg=self.c_row, cursor="hand2", width=2)
        self.icon_v_lbl.pack(side='left', padx=(0, 4))
        self.icon_v_lbl.bind("<Button-1>", lambda e: self.toggle_mute())

        self.badge_v = tk.Label(row_v, text=f"%{self.current_volume}", font=("Segoe UI Variable Text", 8, "bold"), fg=self.c_cyan, bg=self.c_row, width=5, anchor='e')
        self.badge_v.pack(side='right')

        self.slider_v = Windows11Bar(
            row_v, min_val=0, max_val=100, initial=self.current_volume,
            accent_color=self.c_cyan, bg_color=self.c_row,
            command=self.on_volume_change, dpi_scale=self.dpi_scale
        )
        self.slider_v.pack(side='left', fill='x', expand=True)

        # --- 3. GECE IŞIĞI BARI ---
        row_n = tk.Frame(self.frame_display, bg=self.c_row, padx=8, pady=4, highlightthickness=1, highlightbackground=self.c_row_border)
        row_n.pack(fill='x', pady=2)

        self.icon_n_lbl = tk.Label(row_n, text="🌙", font=("Segoe UI Emoji", 10), fg=self.c_amber, bg=self.c_row, width=2)
        self.icon_n_lbl.pack(side='left', padx=(0, 4))

        self.badge_n = tk.Label(row_n, text=f"%{self.warm_tint}", font=("Segoe UI Variable Text", 8, "bold"), fg=self.c_amber, bg=self.c_row, width=5, anchor='e')
        self.badge_n.pack(side='right')

        self.slider_n = Windows11Bar(
            row_n, min_val=0, max_val=50, initial=self.warm_tint,
            accent_color='#f59e0b', bg_color=self.c_row,
            command=self.on_tint_change, dpi_scale=self.dpi_scale
        )
        self.slider_n.pack(side='left', fill='x', expand=True)

        # Kısayol İpucu
        self.tip_lbl = tk.Label(
            self.frame_display,
            text=self.t("hotkey_hint").format(mod=self.get_mod_display_name()),
            font=("Segoe UI", 7), fg='#64748b', bg=self.c_bg,
            wraplength=int(round(314 * self.dpi_scale)), justify='center'
        )
        self.tip_lbl.pack(pady=(4, 0))

    def build_settings_tab(self):
        self.frame_settings = tk.Frame(self.content_frame, bg=self.c_bg)

        box_auto = tk.Frame(self.frame_settings, bg=self.c_row, padx=10, pady=5, highlightthickness=1, highlightbackground=self.c_row_border)
        box_auto.pack(fill='x', pady=(0, 4))

        self.start_var = tk.BooleanVar(value=is_startup_enabled())
        self.chk_st = tk.Checkbutton(
            box_auto, text=self.t("startup"), variable=self.start_var,
            font=("Segoe UI Variable Text", 8), fg=self.c_text_p, bg=self.c_row,
            activebackground=self.c_row, activeforeground=self.c_text_p, selectcolor='#333344',
            cursor="hand2", command=self.toggle_startup
        )
        self.chk_st.pack(anchor='w', pady=(0, 1))

        self.sched_var = tk.BooleanVar(value=self.schedule_enabled)
        self.chk_sc = tk.Checkbutton(
            box_auto, text=self.t("auto_night"), variable=self.sched_var,
            font=("Segoe UI Variable Text", 8), fg=self.c_text_p, bg=self.c_row,
            activebackground=self.c_row, activeforeground=self.c_text_p, selectcolor='#333344',
            cursor="hand2", command=self.toggle_schedule
        )
        self.chk_sc.pack(anchor='w', pady=(0, 1))

        self.bat_var = tk.BooleanVar(value=self.battery_saver_enabled)
        self.chk_bat = tk.Checkbutton(
            box_auto, text=self.t("battery_saver"), variable=self.bat_var,
            font=("Segoe UI Variable Text", 8), fg=self.c_text_p, bg=self.c_row,
            activebackground=self.c_row, activeforeground=self.c_text_p, selectcolor='#333344',
            cursor="hand2", command=self.toggle_battery
        )
        self.chk_bat.pack(anchor='w', pady=(0, 1))

        self.dark_win_var = tk.BooleanVar(value=self.dark_titlebars_enabled)
        self.chk_dark_win = tk.Checkbutton(
            box_auto, text=self.t("dark_titlebars"), variable=self.dark_win_var,
            font=("Segoe UI Variable Text", 8), fg=self.c_text_p, bg=self.c_row,
            activebackground=self.c_row, activeforeground=self.c_text_p, selectcolor='#333344',
            cursor="hand2", command=self.toggle_dark_titlebars
        )
        self.chk_dark_win.pack(anchor='w')

        box_pref = tk.Frame(self.frame_settings, bg=self.c_row, padx=10, pady=5, highlightthickness=1, highlightbackground=self.c_row_border)
        box_pref.pack(fill='x', pady=2)

        lang_row = tk.Frame(box_pref, bg=self.c_row)
        lang_row.pack(fill='x', pady=(0, 4))

        self.lbl_lang_t = tk.Label(lang_row, text=self.t("lang_title"), font=("Segoe UI Variable Text", 8, "bold"), fg=self.c_text_p, bg=self.c_row)
        self.lbl_lang_t.pack(side='left')

        self.btn_lang_tr = tk.Label(
            lang_row, text="TR", font=("Segoe UI", 8, "bold" if self.lang == "tr" else "normal"),
            bg='#0078d4' if self.lang == "tr" else '#333344', fg='#ffffff', padx=6, pady=1, cursor="hand2"
        )
        self.btn_lang_tr.pack(side='right', padx=(2, 0))
        self.btn_lang_tr.bind("<Button-1>", lambda e: self.change_language("tr"))

        self.btn_lang_en = tk.Label(
            lang_row, text="EN", font=("Segoe UI", 8, "bold" if self.lang == "en" else "normal"),
            bg='#0078d4' if self.lang == "en" else '#333344', fg='#ffffff', padx=6, pady=1, cursor="hand2"
        )
        self.btn_lang_en.pack(side='right')
        self.btn_lang_en.bind("<Button-1>", lambda e: self.change_language("en"))

        mod_row = tk.Frame(box_pref, bg=self.c_row)
        mod_row.pack(fill='x')

        self.lbl_mod_t = tk.Label(mod_row, text=self.t("hotkey_mod_title"), font=("Segoe UI Variable Text", 8), fg=self.c_text_s, bg=self.c_row)
        self.lbl_mod_t.pack(anchor='w', pady=(0, 2))

        mod_box = tk.Frame(mod_row, bg=self.c_row)
        mod_box.pack(fill='x')

        self.btn_m1 = tk.Label(
            mod_box, text="Ctrl+Alt", font=("Segoe UI", 7),
            bg='#0078d4' if self.hotkey_mod == "ctrl_alt" else '#333344', fg='#ffffff', padx=4, pady=1, cursor="hand2"
        )
        self.btn_m1.pack(side='left', fill='x', expand=True, padx=(0, 1))
        self.btn_m1.bind("<Button-1>", lambda e: self.change_hotkey_mod("ctrl_alt"))

        self.btn_m2 = tk.Label(
            mod_box, text="Ctrl+Shift", font=("Segoe UI", 7),
            bg='#0078d4' if self.hotkey_mod == "ctrl_shift" else '#333344', fg='#ffffff', padx=4, pady=1, cursor="hand2"
        )
        self.btn_m2.pack(side='left', fill='x', expand=True, padx=(1, 1))
        self.btn_m2.bind("<Button-1>", lambda e: self.change_hotkey_mod("ctrl_shift"))

        self.btn_m3 = tk.Label(
            mod_box, text="Alt+Shift", font=("Segoe UI", 7),
            bg='#0078d4' if self.hotkey_mod == "alt_shift" else '#333344', fg='#ffffff', padx=4, pady=1, cursor="hand2"
        )
        self.btn_m3.pack(side='right', fill='x', expand=True, padx=(1, 0))
        self.btn_m3.bind("<Button-1>", lambda e: self.change_hotkey_mod("alt_shift"))

        box_up = tk.Frame(self.frame_settings, bg=self.c_row, padx=10, pady=4, highlightthickness=1, highlightbackground=self.c_row_border)
        box_up.pack(fill='x', pady=2)

        u_head = tk.Frame(box_up, bg=self.c_row)
        u_head.pack(fill='x')

        self.lbl_u_title = tk.Label(u_head, text=self.t("version_status"), font=("Segoe UI Variable Text", 8, "bold"), fg=self.c_text_p, bg=self.c_row)
        self.lbl_u_title.pack(side='left')

        self.update_status_lbl = tk.Label(
            u_head, text=self.t("up_to_date").format(ver=APP_VERSION),
            font=("Segoe UI", 7), fg='#10b981', bg=self.c_row
        )
        self.update_status_lbl.pack(side='right')

        self.btn_chk = FluentPill(
            box_up, text=self.t("check_updates"), icon_str="🔄",
            command=self.check_for_updates, bg='#2b2b38', hover_bg='#38384a',
            fg='#e2e8f0', font_size=8
        )
        self.btn_chk.pack(fill='x', pady=(3, 0))

    def switch_tab(self, tab):
        self.active_tab = tab
        if tab == "display":
            self.frame_settings.pack_forget()
            self.frame_display.pack(fill='both', expand=True)
            self.tab_ctrl_btn.config(bg='#272734', fg='#ffffff', font=("Segoe UI Variable Text", 8, "bold"))
            self.tab_sett_btn.config(bg='#141419', fg=self.c_text_s, font=("Segoe UI Variable Text", 8))
        else:
            self.frame_display.pack_forget()
            self.frame_settings.pack(fill='both', expand=True)
            self.tab_sett_btn.config(bg='#272734', fg='#ffffff', font=("Segoe UI Variable Text", 8, "bold"))
            self.tab_ctrl_btn.config(bg='#141419', fg=self.c_text_s, font=("Segoe UI Variable Text", 8))

    def change_language(self, new_lang):
        self.lang = new_lang
        self.save_config()
        self.refresh_ui_texts()
        if hasattr(self, 'tray_icon'):
            self.tray_icon.menu = self._build_tray_menu()
            try:
                self.tray_icon.update_menu()
            except Exception:
                pass

    def change_hotkey_mod(self, new_mod):
        self.hotkey_mod = new_mod
        self.save_config()
        self.btn_m1.config(bg='#0078d4' if self.hotkey_mod == "ctrl_alt" else '#333344')
        self.btn_m2.config(bg='#0078d4' if self.hotkey_mod == "ctrl_shift" else '#333344')
        self.btn_m3.config(bg='#0078d4' if self.hotkey_mod == "alt_shift" else '#333344')
        self.tip_lbl.config(text=self.t("hotkey_hint").format(mod=self.get_mod_display_name()))
        self.hotkey_mgr.reload_hotkeys()

    def refresh_ui_texts(self):
        self.tab_ctrl_btn.config(text=f"🎛️ {self.t('tab_display')}")
        self.tab_sett_btn.config(text=f"⚙️ {self.t('tab_settings')}")
        self.p_cinema.set_text(self.t("p_cinema"))
        self.p_office.set_text(self.t("p_office"))
        self.p_boost.set_text(self.t("p_boost"))
        self.p_dark.set_text(self.t("p_dark_mode"))
        self.tip_lbl.config(text=self.t("hotkey_hint").format(mod=self.get_mod_display_name()))
        self.btn_rst.set_text(self.t("btn_reset"))
        self.btn_q.set_text(self.t("btn_quit"))
        self.footer_lbl.config(text=self.t("footer").format(ver=APP_VERSION))

        self.chk_st.config(text=self.t("startup"))
        self.chk_sc.config(text=self.t("auto_night"))
        self.chk_bat.config(text=self.t("battery_saver"))
        self.chk_dark_win.config(text=self.t("dark_titlebars"))
        self.lbl_lang_t.config(text=self.t("lang_title"))
        self.lbl_mod_t.config(text=self.t("hotkey_mod_title"))
        self.lbl_u_title.config(text=self.t("version_status"))
        self.update_status_lbl.config(text=self.t("up_to_date").format(ver=APP_VERSION))
        self.btn_chk.set_text(self.t("check_updates"))

        self.btn_lang_tr.config(bg='#0078d4' if self.lang == "tr" else '#333344', font=("Segoe UI", 8, "bold" if self.lang == "tr" else "normal"))
        self.btn_lang_en.config(bg='#0078d4' if self.lang == "en" else '#333344', font=("Segoe UI", 8, "bold" if self.lang == "en" else "normal"))

    def setup_events(self):
        self.root.bind("<FocusOut>", self._on_focus_out)
        self.root.bind("<Escape>", lambda e: self.hide_popup())

    def _on_focus_out(self, event):
        if getattr(self, '_dialog_open', False):
            return
        self.hide_popup()

    def on_monitor_slider_change(self, device_name, val):
        """Tek bir monitörün parlaklığını diğer monitörleri etkilemeden günceller."""
        val = max(20, min(100, int(val)))
        self.monitor_brightness[device_name] = val
        if device_name == self.monitor_devices[0]:
            self.current_brightness = val
        if device_name in self.monitor_widgets:
            _, badge = self.monitor_widgets[device_name]
            badge.config(text=f"%{val}")
        apply_gamma_to_device(device_name, val, self.warm_tint)
        self.schedule_save_config()

    def set_all_monitors_brightness(self, val):
        """Tüm bağlı monitörleri eşzamanlı olarak belirli parlaklığa getirir."""
        val = max(20, min(100, int(val)))
        self.current_brightness = val
        for dev in self.monitor_devices:
            self.monitor_brightness[dev] = val
            if dev in self.monitor_widgets:
                slider, badge = self.monitor_widgets[dev]
                slider.set(val)
                badge.config(text=f"%{val}")
            apply_gamma_to_device(dev, val, self.warm_tint)
        self.schedule_save_config()

    def apply_all_saved_gammas(self):
        """Her monitöre kendi kayıtlı parlaklığını ve ortak gece ışığını uygular."""
        for dev in self.monitor_devices:
            b_val = self.monitor_brightness.get(dev, self.current_brightness)
            apply_gamma_to_device(dev, b_val, self.warm_tint)

    def on_volume_change(self, val):
        val = int(val)
        self.current_volume = val
        self.badge_v.config(text=f"%{val}", fg=self.c_cyan)
        self.icon_v_lbl.config(text="🔊", fg=self.c_cyan)
        self.audio.set_volume(val)

    def on_tint_change(self, val):
        val = int(val)
        self.warm_tint = val
        self.badge_n.config(text=f"%{val}")
        self.apply_all_saved_gammas()
        self.schedule_save_config()

    def sync_audio_ui(self, force_refresh=True):
        vol = self.audio.get_volume(force_refresh=force_refresh)
        muted = self.audio.is_muted(force_refresh=False)
        self.current_volume = vol
        self.slider_v.set(vol)
        if muted:
            self.badge_v.config(text=self.t("muted_label"), fg='#f87171')
            self.icon_v_lbl.config(text="🔇", fg='#f87171')
        else:
            self.badge_v.config(text=f"%{vol}", fg=self.c_cyan)
            self.icon_v_lbl.config(text="🔊", fg=self.c_cyan)

    def toggle_mute(self):
        muted = self.audio.toggle_mute()
        if muted:
            self.badge_v.config(text=self.t("muted_label"), fg='#f87171')
            self.icon_v_lbl.config(text="🔇", fg='#f87171')
            self.osd.show(self.t("osd_mute"), 0, icon="🔇", bar_color="#ef4444")
        else:
            vol = self.audio.get_volume(force_refresh=False)
            self.current_volume = vol
            self.badge_v.config(text=f"%{vol}", fg=self.c_cyan)
            self.icon_v_lbl.config(text="🔊", fg=self.c_cyan)
            self.slider_v.set(vol)
            self.osd.show(self.t("osd_volume"), vol, icon="🔊", bar_color="#00e5ff")

    def toggle_devcpp_dark(self):
        if not self.devcpp_theme.exists():
            self.osd.show(self.t("devcpp_not_found"), 0, icon="⚠️", bar_color="#f59e0b")
            return

        currently_dark = self.devcpp_theme.is_dark_applied()
        result = self.devcpp_theme.restore_original_theme() if currently_dark else self.devcpp_theme.apply_dark_theme()

        if result == "running":
            apply_dark_titlebars_to_legacy_windows()
            self._dialog_open = True
            try:
                messagebox.showinfo(self.t("devcpp_running_title"), self.t("devcpp_running_msg"), parent=self.root)
            finally:
                self._dialog_open = False
        elif result == "applied":
            self.p_dark.set_active(True)
            self.osd.show(self.t("osd_dark_on"), 100, icon="🌗", bar_color="#00e5ff")
        elif result == "restored":
            self.p_dark.set_active(False)
            self.osd.show(self.t("osd_dark_off"), 100, icon="☀️", bar_color="#10b981")

    def toggle_dark_titlebars(self):
        self.dark_titlebars_enabled = self.dark_win_var.get()
        self.save_config()
        if self.dark_titlebars_enabled:
            apply_dark_titlebars_to_legacy_windows()

    def set_preset(self, b_val, tint_val, vol_val=None, preset_name=None):
        self.warm_tint = int(tint_val)
        self.slider_n.set(self.warm_tint)
        self.badge_n.config(text=f"%{self.warm_tint}")
        self.set_all_monitors_brightness(b_val)

        if vol_val is not None:
            self.slider_v.set(vol_val)
            self.on_volume_change(vol_val)

        self.p_cinema.set_active(preset_name == "cinema")
        self.p_office.set_active(preset_name == "office")
        self.p_boost.set_active(preset_name == "boost")

    def apply_boost_mode(self):
        if not self.boost_active:
            self._pre_boost_state = (
                dict(self.monitor_brightness),
                self.current_brightness,
                self.warm_tint,
                self.audio.get_volume(force_refresh=True),
                self.audio.is_muted(force_refresh=False),
            )
            self.boost_active = True
            self.audio.boost_all_sessions()
            self.set_preset(100, 0, 100, "boost")
            self.osd.show(self.t("osd_boost_on"), 100, icon="⚡", bar_color="#00e5ff")
        else:
            self.boost_active = False
            self.audio.restore_sessions()
            if self._pre_boost_state:
                prev_mons, prev_b, prev_t, prev_v, prev_m = self._pre_boost_state
                self.warm_tint = prev_t
                self.slider_n.set(prev_t)
                self.badge_n.config(text=f"%{prev_t}")
                self.current_brightness = prev_b
                for dev in self.monitor_devices:
                    b_val = prev_mons.get(dev, prev_b)
                    self.monitor_brightness[dev] = b_val
                    if dev in self.monitor_widgets:
                        sl, bd = self.monitor_widgets[dev]
                        sl.set(b_val)
                        bd.config(text=f"%{b_val}")
                    apply_gamma_to_device(dev, b_val, self.warm_tint)
                self.slider_v.set(prev_v)
                self.on_volume_change(prev_v)
                if prev_m and not self.audio.is_muted():
                    self.audio.toggle_mute()
                    self.sync_audio_ui(force_refresh=False)
                self.p_boost.set_active(False)
                self._pre_boost_state = None
            else:
                self.p_boost.set_active(False)
            self.osd.show(self.t("osd_boost_off"), self.current_volume, icon="🔊", bar_color="#10b981")

    def reset_all(self):
        if self.boost_active:
            self.boost_active = False
            self.audio.restore_sessions()
            self._pre_boost_state = None

        self.warm_tint = 0
        self.slider_n.set(0)
        self.badge_n.config(text="%0")
        self.set_all_monitors_brightness(100)
        restore_to_factory_defaults()

        if self.audio.is_muted(force_refresh=True):
            self.audio.toggle_mute()
        self.sync_audio_ui(force_refresh=False)

        self.p_cinema.set_active(False)
        self.p_office.set_active(False)
        self.p_boost.set_active(False)

        self.save_config()
        self.osd.show(self.t("osd_reset"), 100, icon="☀️", bar_color="#10b981")

    def toggle_startup(self):
        set_startup(self.start_var.get())

    def toggle_schedule(self):
        self.schedule_enabled = self.sched_var.get()
        self._last_schedule_state = None
        self.save_config()

    def toggle_battery(self):
        self.battery_saver_enabled = self.bat_var.get()
        self.save_config()

    def check_for_updates(self):
        def worker():
            try:
                self.root.after(0, lambda: self.update_status_lbl.config(text=self.t("checking"), fg='#00e5ff'))
                req = urllib.request.Request(
                    f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest",
                    headers={"User-Agent": "Lumina-App"}
                )
                with urllib.request.urlopen(req, timeout=4) as response:
                    data = json.loads(response.read().decode())
                    tag = data.get("tag_name", "").lstrip("vV")
                    if tag and parse_version(tag) > parse_version(APP_VERSION):
                        self.root.after(0, lambda: self.update_status_lbl.config(text=f"{self.t('update_available')} (v{tag})", fg='#fbbf24'))
                    else:
                        self.root.after(0, lambda: self.update_status_lbl.config(text=self.t("latest"), fg='#10b981'))
            except Exception:
                self.root.after(0, lambda: self.update_status_lbl.config(text=self.t("conn_error"), fg='#94a3b8'))
        threading.Thread(target=worker, daemon=True).start()

    # --- Event-Driven Hotkey Dispatch ---
    def _on_hotkey_signal(self, hk_id):
        if not self.hotkeys_enabled:
            return
        self.root.after(0, lambda: self._handle_hotkey(hk_id))

    def _handle_hotkey(self, hk_id):
        if hk_id == Win32HotkeyManager.HK_BRIGHT_UP:
            self.apply_hotkey_brightness(min(100, self.current_brightness + 5))
        elif hk_id == Win32HotkeyManager.HK_BRIGHT_DOWN:
            self.apply_hotkey_brightness(max(20, self.current_brightness - 5))
        elif hk_id == Win32HotkeyManager.HK_VOL_UP:
            cur_v = self.audio.get_volume(force_refresh=True)
            self.apply_hotkey_volume(min(100, cur_v + 5))
        elif hk_id == Win32HotkeyManager.HK_VOL_DOWN:
            cur_v = self.audio.get_volume(force_refresh=True)
            self.apply_hotkey_volume(max(0, cur_v - 5))
        elif hk_id == Win32HotkeyManager.HK_BOOST:
            self.apply_boost_mode()
        elif hk_id == Win32HotkeyManager.HK_MUTE:
            self.toggle_mute()
        elif hk_id == Win32HotkeyManager.HK_NIGHT:
            new_tint = 30 if self.warm_tint == 0 else 0
            self.apply_hotkey_tint(new_tint)

    def apply_hotkey_brightness(self, val):
        self.set_all_monitors_brightness(val)
        self.osd.show(self.t("osd_brightness"), val, icon="☀️", bar_color="#00e5ff")

    def apply_hotkey_volume(self, val):
        self.slider_v.set(val)
        self.on_volume_change(val)
        self.osd.show(self.t("osd_volume"), val, icon="🔊", bar_color="#00e5ff")

    def apply_hotkey_tint(self, val):
        self.slider_n.set(val)
        self.on_tint_change(val)
        txt = self.t("osd_night_on") if val > 0 else self.t("osd_night_off")
        self.osd.show(txt, val, icon="🌙", bar_color="#fbbf24")

    # --- Uyku / Kilit Ekranı / Oyun Sonrası Monitör Bazlı Gamma Koruyucu (4 sn) ---
    def gamma_watchdog(self):
        try:
            for dev in self.monitor_devices:
                b_val = self.monitor_brightness.get(dev, self.current_brightness)
                if check_device_gamma_drifted(dev, b_val, self.warm_tint):
                    apply_gamma_to_device(dev, b_val, self.warm_tint)
        except Exception:
            pass
        self.root.after(4000, self.gamma_watchdog)

    # --- Arka Plan Otomasyon & Batarya (30 sn) ---
    def background_checks(self):
        try:
            if self.battery_saver_enabled:
                ac_line, _ = get_battery_status()
                if ac_line == 0 and self.last_battery_state == 1:
                    if self.current_brightness > 50:
                        self.set_all_monitors_brightness(50)
                        self.osd.show(self.t("osd_battery"), 50, icon="🔋", bar_color="#fbbf24")
                self.last_battery_state = ac_line

            if self.schedule_enabled:
                cur_hour = time.localtime().tm_hour
                cur_state = "night" if (cur_hour >= 20 or cur_hour < 8) else "day"
                if cur_state != self._last_schedule_state:
                    self._last_schedule_state = cur_state
                    if cur_state == "night":
                        self.warm_tint = 25
                        self.slider_n.set(25)
                        self.badge_n.config(text="%25")
                        self.set_all_monitors_brightness(40)
                    else:
                        self.warm_tint = 0
                        self.slider_n.set(0)
                        self.badge_n.config(text="%0")
                        self.set_all_monitors_brightness(100)
        except Exception:
            pass

        self.root.after(30000, self.background_checks)

    def _check_monitor_hotplug(self):
        """Yeni bir harici monitör takıldıysa veya çıkarıldıysa arayüzü anında günceller."""
        if self._override_monitors is not None:
            return
        live_monitors = get_monitor_devices()
        if live_monitors != self.monitor_devices:
            self.monitor_devices = live_monitors
            self._sync_monitor_dict()
            self._recalc_window_size()
            self._rebuild_monitor_rows()
            self.apply_all_saved_gammas()

    def show_popup(self):
        self._check_monitor_hotplug()
        self.sync_audio_ui(force_refresh=True)
        self.p_dark.set_active(self.devcpp_theme.is_dark_applied())

        _, _, right, bottom = get_work_area()
        margin = int(round(12 * self.dpi_scale))
        x = right - self.width - margin
        y = bottom - self.height - margin

        self.root.geometry(f"{self.width}x{self.height}+{x}+{y}")
        self.root.deiconify()
        self.root.lift()
        try:
            hwnd = user32.GetAncestor(self.root.winfo_id(), 3)
            if hwnd:
                user32.SetForegroundWindow(hwnd)
        except Exception:
            pass
        self.root.focus_force()
        self.is_visible = True

    def hide_popup(self):
        if self.is_visible:
            self.root.withdraw()
            self.is_visible = False
            self._last_hide_time = time.monotonic()
            self.root.after(100, trim_memory)

    def toggle_popup(self):
        if self.is_visible:
            self.hide_popup()
        else:
            if (time.monotonic() - self._last_hide_time) < 0.25:
                return
            self.show_popup()

    def _build_tray_menu(self):
        return pystray.Menu(
            pystray.MenuItem(self.t("tray_open"), lambda: self.root.after(0, self.toggle_popup), default=True),
            pystray.MenuItem(self.t("tray_boost"), lambda: self.root.after(0, self.apply_boost_mode)),
            pystray.MenuItem(self.t("tray_cinema"), lambda: self.root.after(0, lambda: self.set_preset(30, 25, 75, "cinema"))),
            pystray.MenuItem(self.t("tray_devcpp"), lambda: self.root.after(0, self.toggle_devcpp_dark)),
            pystray.MenuItem(self.t("btn_reset"), lambda: self.root.after(0, self.reset_all)),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(self.t("btn_quit"), lambda: self.root.after(0, self.quit_app))
        )

    def setup_tray(self):
        ico_path = get_resource_path("app_icon.ico")
        if os.path.exists(ico_path):
            try:
                tray_img = Image.open(ico_path)
            except Exception:
                tray_img = Image.new("RGB", (64, 64), (0, 120, 212))
        else:
            tray_img = Image.new("RGB", (64, 64), (0, 120, 212))

        self.tray_icon = pystray.Icon(
            APP_NAME,
            tray_img,
            f"{APP_NAME} v{APP_VERSION}",
            menu=self._build_tray_menu()
        )
        threading.Thread(target=self.tray_icon.run, daemon=True).start()

    def quit_app(self):
        self.save_config()
        if self.boost_active:
            self.audio.restore_sessions()
        if hasattr(self, 'hotkey_mgr'):
            self.hotkey_mgr.stop()
        restore_to_factory_defaults()
        if hasattr(self, 'tray_icon'):
            self.tray_icon.stop()
        self.root.destroy()
        sys.exit(0)


def acquire_single_instance():
    h_mutex = kernel32.CreateMutexW(None, False, MUTEX_NAME)
    if kernel32.GetLastError() == 183:  # ERROR_ALREADY_EXISTS
        EVENT_MODIFY_STATE = 0x0002
        h_ev = kernel32.OpenEventW(EVENT_MODIFY_STATE, False, WAKEUP_EVENT_NAME)
        if h_ev:
            kernel32.SetEvent(h_ev)
            kernel32.CloseHandle(h_ev)
        if h_mutex:
            kernel32.CloseHandle(h_mutex)
        return None, None
    h_event = kernel32.CreateEventW(None, False, False, WAKEUP_EVENT_NAME)
    return h_mutex, h_event


def main():
    h_mutex, h_event = acquire_single_instance()
    if not h_mutex:
        sys.exit(0)

    start_minimized = ("--minimized" in sys.argv)
    root = tk.Tk()
    app = LuminaApp(root, wakeup_event=h_event, start_minimized=start_minimized)
    app.apply_all_saved_gammas()
    try:
        root.mainloop()
    finally:
        restore_to_factory_defaults()
        if h_event:
            kernel32.CloseHandle(h_event)
        if h_mutex:
            kernel32.CloseHandle(h_mutex)

if __name__ == '__main__':
    main()
