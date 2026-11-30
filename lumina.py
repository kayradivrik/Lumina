import os
import sys
import json
import time
import ctypes
import threading
import gc
import winreg
import urllib.request
from ctypes import wintypes, c_float
import tkinter as tk
import tkinter.font as tkfont
from PIL import Image, ImageDraw, ImageTk
import pystray

# --- PyCAW Core Audio API ---
try:
    from pycaw.pycaw import AudioUtilities
    HAS_AUDIO = True
except Exception:
    HAS_AUDIO = False

APP_NAME = "Lumina"
APP_VERSION = "3.3.0"
APP_AUTHOR = "Kayra"
GITHUB_REPO = "kayra/Lumina"
REG_RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
CONFIG_FILE = os.path.join(os.environ.get('LOCALAPPDATA', os.path.expanduser('~')), 'Lumina_config.json')

# --- Çoklu Dil Sözlüğü (i18n) ---
STRINGS = {
    "tr": {
        "tab_display": "Kontrol",
        "tab_settings": "Ayarlar",
        "p_cinema": "Sinema",
        "p_office": "Ofis",
        "p_boost": "Film & Boost ⚡",
        "p_dark_mode": "Dev-C++ Koyu Mod 🌗",
        "brightness": "Ekran Parlaklığı",
        "night_light": "Gece Işığı",
        "volume": "Sistem Sesi",
        "hotkey_hint": "{mod} + Oklar: Parlaklık/Ses • D: Koyu Mod • B: Boost • M: Sessiz",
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
        "osd_boost": "Film & Ses Boost Aktif",
        "osd_dark_on": "Dev-C++ Koyu Mod: Açık",
        "osd_dark_off": "Koyu Mod: Kapalı",
        "osd_night_on": "Gece Işığı Açık",
        "osd_night_off": "Gece Işığı Kapalı",
        "osd_reset": "Varsayılan Ayarlara Sıfırlandı",
        "osd_battery": "Pil Tasarruf Modu (%50)",
        "tray_open": "Lumina Aç / Gizle",
        "footer": "Lumina v{ver} • Windows 11 Fluent Center"
    },
    "en": {
        "tab_display": "Control",
        "tab_settings": "Settings",
        "p_cinema": "Cinema",
        "p_office": "Office",
        "p_boost": "Movie & Boost ⚡",
        "p_dark_mode": "Dev-C++ Dark Mode 🌗",
        "brightness": "Screen Brightness",
        "night_light": "Night Light",
        "volume": "Master Volume",
        "hotkey_hint": "{mod} + Arrows: Brightness/Vol • D: Dark Mode • B: Boost • M: Mute",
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
        "osd_boost": "Movie & Audio Boost Active",
        "osd_dark_on": "Dev-C++ Dark Mode: ON",
        "osd_dark_off": "Dark Mode: OFF",
        "osd_night_on": "Night Light ON",
        "osd_night_off": "Night Light OFF",
        "osd_reset": "Restored to Defaults",
        "osd_battery": "Battery Saver Mode (50%)",
        "tray_open": "Open / Hide Lumina",
        "footer": "Lumina v{ver} • Windows 11 Fluent Center"
    }
}

def get_resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), relative_path)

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

class SYSTEM_POWER_STATUS(ctypes.Structure):
    _fields_ = [
        ('ACLineStatus', wintypes.BYTE),
        ('BatteryFlag', wintypes.BYTE),
        ('BatteryLifePercent', wintypes.BYTE),
        ('Reserved1', wintypes.BYTE),
        ('BatteryLifeTime', wintypes.DWORD),
        ('BatteryFullLifeTime', wintypes.DWORD)
    ]

class MAGCOLOREFFECT(ctypes.Structure):
    _fields_ = [('transform', (c_float * 5) * 5)]

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
kernel32 = ctypes.windll.kernel32
psapi = ctypes.windll.psapi
dwmapi = ctypes.windll.dwmapi

_reusable_ramp = RAMP()

def restore_to_factory_defaults():
    """Standart 1:1 lineer fabrika gamma rampasını doğrudan uygular (saf %100 doğal ekran)."""
    for i in range(256):
        val = min(65535, i * 257)
        _reusable_ramp.Red[i] = val
        _reusable_ramp.Green[i] = val
        _reusable_ramp.Blue[i] = val

    hdc = user32.GetDC(0)
    if hdc:
        try:
            gdi32.SetDeviceGammaRamp(hdc, ctypes.byref(_reusable_ramp))
        finally:
            user32.ReleaseDC(0, hdc)

def trim_memory():
    try:
        gc.collect()
        current_process = kernel32.GetCurrentProcess()
        psapi.EmptyWorkingSet(current_process)
    except Exception:
        pass

def apply_gamma(brightness_percent, warm_tint_percent=0):
    if brightness_percent >= 100 and warm_tint_percent <= 0:
        restore_to_factory_defaults()
        return

    b_factor = max(0.20, min(1.0, brightness_percent / 100.0))
    warm_factor = max(0.0, min(0.50, warm_tint_percent / 100.0))

    red_factor = b_factor
    green_factor = b_factor * (1.0 - (warm_factor * 0.25))
    blue_factor = b_factor * (1.0 - warm_factor)

    for i in range(256):
        r_val = int(i * 256 * red_factor)
        g_val = int(i * 256 * green_factor)
        b_val = int(i * 256 * blue_factor)

        _reusable_ramp.Red[i] = min(65535, r_val)
        _reusable_ramp.Green[i] = min(65535, g_val)
        _reusable_ramp.Blue[i] = min(65535, b_val)

    hdc = user32.GetDC(0)
    if hdc:
        try:
            gdi32.SetDeviceGammaRamp(hdc, ctypes.byref(_reusable_ramp))
        finally:
            user32.ReleaseDC(0, hdc)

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
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_RUN_KEY, 0, winreg.KEY_SET_VALUE)
        if enabled:
            exe_path = sys.executable if getattr(sys, 'frozen', False) else os.path.abspath(__file__)
            winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, f'"{exe_path}"')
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
        hwnd = user32.GetAncestor(tk_window.winfo_id(), 3)  # GA_ROOT
        if hwnd:
            # DWMWA_WINDOW_CORNER_PREFERENCE = 33 -> DWMWCP_ROUND (2)
            c_round = ctypes.c_int(2)
            dwmapi.DwmSetWindowAttribute(hwnd, 33, ctypes.byref(c_round), 4)
            # DWMWA_USE_IMMERSIVE_DARK_MODE = 20 -> True (1)
            c_dark = ctypes.c_int(1)
            dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(c_dark), 4)
            # DWMWA_BORDER_COLOR = 34 -> #303038
            c_border = ctypes.c_int(0x383030)
            dwmapi.DwmSetWindowAttribute(hwnd, 34, ctypes.byref(c_border), 4)
    except Exception:
        pass


# --- Eski Uygulamalar İçin Donanımsal Koyu Mod Yöneticisi (Dev-C++, Notepad, vb.) ---
class LegacyDarkModeController:
    """
    Dev-C++, eski Notepad ve Win32 GDI uygulamaları için donanımsal renk dönüşüm matrisi
    ve DWM koyu başlık çubuğu motoru.
    """
    def __init__(self):
        self.mag = None
        self.is_active = False
        self.init_mag()

    def init_mag(self):
        try:
            self.mag = ctypes.windll.magnification
            if hasattr(self.mag, 'MagInitialize'):
                self.mag.MagInitialize()
        except Exception:
            self.mag = None

    def apply_dark_titlebars(self):
        """Dev-C++ ve açık tüm Win32 pencerelerinin başlık çubuğunu siyah Windows 11 koyu temasına çevirir"""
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

    def set_dark_mode(self, active):
        if not self.mag:
            self.init_mag()
        if not self.mag or not hasattr(self.mag, 'MagSetFullscreenColorEffect'):
            return False

        try:
            if active:
                # Akıllı IDE Koyu Mod Matrisi:
                # Kör edici beyaz editör zeminini (#ffffff) modern koyu antrasite (#18181c) çevirir.
                # Siyah kod metinlerini yumuşak, net okunur açık renge (#e2e8f0) çevirir.
                # Sıcak tonlama ile sıfır göz yorgunluğu sağlar.
                dark_matrix = MAGCOLOREFFECT()
                dark_matrix.transform[0][0] = -0.78
                dark_matrix.transform[1][1] = -0.78
                dark_matrix.transform[2][2] = -0.72
                dark_matrix.transform[3][3] = 1.0

                dark_matrix.transform[4][0] = 0.88
                dark_matrix.transform[4][1] = 0.88
                dark_matrix.transform[4][2] = 0.80
                dark_matrix.transform[4][4] = 1.0

                self.mag.MagSetFullscreenColorEffect(ctypes.byref(dark_matrix))
                self.apply_dark_titlebars()
                self.is_active = True
                return True
            else:
                # Standart 1:1 Doğal Kimlik Matrisi
                id_matrix = MAGCOLOREFFECT()
                for i in range(5):
                    id_matrix.transform[i][i] = 1.0
                self.mag.MagSetFullscreenColorEffect(ctypes.byref(id_matrix))
                self.is_active = False
                return True
        except Exception:
            return False

    def toggle(self):
        new_state = not self.is_active
        self.set_dark_mode(new_state)
        return new_state

    def cleanup(self):
        try:
            if self.is_active:
                self.set_dark_mode(False)
            if self.mag and hasattr(self.mag, 'MagUninitialize'):
                self.mag.MagUninitialize()
        except Exception:
            pass


# --- Audio Controller (Core Audio API) ---
class AudioController:
    def __init__(self):
        self.device = None
        self.vol_endpoint = None
        self.init_audio()

    def init_audio(self):
        if not HAS_AUDIO:
            return
        try:
            self.device = AudioUtilities.GetSpeakers()
            if self.device:
                self.vol_endpoint = self.device.EndpointVolume
        except Exception:
            self.vol_endpoint = None

    def get_volume(self):
        try:
            if not self.vol_endpoint:
                self.init_audio()
            if self.vol_endpoint:
                scalar = self.vol_endpoint.GetMasterVolumeLevelScalar()
                return int(round(scalar * 100))
        except Exception:
            pass
        return 50

    def set_volume(self, percent):
        try:
            if not self.vol_endpoint:
                self.init_audio()
            if self.vol_endpoint:
                scalar = max(0.0, min(1.0, percent / 100.0))
                self.vol_endpoint.SetMasterVolumeLevelScalar(scalar, None)
                if percent > 0 and self.is_muted():
                    self.vol_endpoint.SetMute(False, None)
                return True
        except Exception:
            pass
        return False

    def is_muted(self):
        try:
            if not self.vol_endpoint:
                self.init_audio()
            if self.vol_endpoint:
                return bool(self.vol_endpoint.GetMute())
        except Exception:
            pass
        return False

    def toggle_mute(self):
        try:
            if not self.vol_endpoint:
                self.init_audio()
            if self.vol_endpoint:
                muted = not self.is_muted()
                self.vol_endpoint.SetMute(muted, None)
                return muted
        except Exception:
            pass
        return False


# --- Windows 11 Birebir Ses / Parlaklık Barı (Custom Canvas Slider) ---
class Windows11Bar(tk.Canvas):
    def __init__(self, parent, min_val=0, max_val=100, initial=50,
                 accent_color='#00e5ff', bg_color='#25252e',
                 command=None, height=26, **kwargs):
        super().__init__(parent, height=height, bg=bg_color, bd=0,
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

        pad_x = 10
        cy = h // 2
        track_h = 4
        track_w = w - (2 * pad_x)

        ratio = (self.val - self.min_val) / max(1, (self.max_val - self.min_val))
        ratio = max(0.0, min(1.0, ratio))
        thumb_x = pad_x + int(ratio * track_w)

        # 1. Açık gri boş ray
        self.create_line(pad_x, cy, pad_x + track_w, cy, fill=self.track_gray, width=track_h, capstyle='round')

        # 2. Canlı Cyan dolu ray
        if thumb_x > pad_x:
            self.create_line(pad_x, cy, thumb_x, cy, fill=self.accent_color, width=track_h, capstyle='round')

        # 3. Windows 11 Dairesel Tutamaç:
        halo_r = 10 if (self.is_hovered or self.is_dragging) else 9
        self.create_oval(thumb_x - halo_r, cy - halo_r, thumb_x + halo_r, cy + halo_r,
                          fill='#2e2e36', outline='#40404c' if (self.is_hovered or self.is_dragging) else '')

        core_r = 6
        self.create_oval(thumb_x - core_r, cy - core_r, thumb_x + core_r, cy + core_r,
                          fill=self.accent_color, outline='')

    def _update_from_x(self, x):
        pad_x = 10
        track_w = self.winfo_width() - (2 * pad_x)
        if track_w <= 0:
            return
        ratio = (x - pad_x) / track_w
        ratio = max(0.0, min(1.0, ratio))
        new_val = int(self.min_val + ratio * (self.max_val - self.min_val))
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


# --- Windows 11 Pill Buton (Ön Ayarlar & İşlemler) ---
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
            font=("Segoe UI Variable Text", font_size, "bold" if self.is_active else "normal"),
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
        self.text_lbl.config(bg=cur_bg, fg=cur_fg, font=("Segoe UI Variable Text", 8, "bold" if active else "normal"))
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
    def __init__(self, master):
        self.window = tk.Toplevel(master)
        self.window.overrideredirect(True)
        self.window.attributes('-topmost', True)
        self.window.attributes('-alpha', 0.96)
        self.window.configure(bg='#1c1c22')
        self.window.withdraw()

        self.width = 240
        self.height = 50
        self.hide_timer = None

        border = tk.Frame(self.window, bg='#30303c', padx=1, pady=1)
        border.pack(fill='both', expand=True)

        card = tk.Frame(border, bg='#1c1c22', padx=12, pady=6)
        card.pack(fill='both', expand=True)

        top_row = tk.Frame(card, bg='#1c1c22')
        top_row.pack(fill='x')

        self.icon_lbl = tk.Label(top_row, text="☀️", font=("Segoe UI Emoji", 10), fg='#00e5ff', bg='#1c1c22')
        self.icon_lbl.pack(side='left')

        self.text_lbl = tk.Label(top_row, text="Parlaklık", font=("Segoe UI Variable Text", 9, "bold"), fg='#ffffff', bg='#1c1c22')
        self.text_lbl.pack(side='left', padx=(6, 0))

        self.val_lbl = tk.Label(top_row, text="%100", font=("Segoe UI Variable Text", 8, "bold"), fg='#00e5ff', bg='#1c1c22')
        self.val_lbl.pack(side='right')

        self.bar_bg = tk.Frame(card, bg='#33333f', height=4)
        self.bar_bg.pack(fill='x', pady=(5, 0))
        self.bar_bg.pack_propagate(False)

        self.bar_fill = tk.Frame(self.bar_bg, bg='#00e5ff', width=200, height=4)
        self.bar_fill.place(x=0, y=0, relheight=1.0)

        apply_fluent_window_style(self.window)

    def show(self, text, val_percent, icon="☀️", bar_color="#00e5ff"):
        sw = self.window.winfo_screenwidth()
        sh = self.window.winfo_screenheight()
        x = (sw - self.width) // 2
        y = sh - self.height - 70

        self.window.geometry(f"{self.width}x{self.height}+{x}+{y}")
        self.text_lbl.config(text=text)
        self.val_lbl.config(text=f"%{val_percent}")
        self.icon_lbl.config(text=icon)
        self.bar_fill.config(bg=bar_color)

        rel_w = max(0.04, min(1.0, val_percent / 100.0))
        self.bar_fill.place(x=0, y=0, relwidth=rel_w, relheight=1.0)

        self.window.deiconify()
        self.window.lift()

        if self.hide_timer:
            self.window.after_cancel(self.hide_timer)
        self.hide_timer = self.window.after(1400, self.window.withdraw)


# --- Lumina v3.3 Ana Uygulama ---
class LuminaApp:
    def __init__(self, root):
        self.root = root
        self.is_visible = False
        self.current_brightness = 100
        self.warm_tint = 0
        self.active_tab = "display"

        # Audio & Legacy Dark Mode Controllers
        self.audio = AudioController()
        self.current_volume = self.audio.get_volume()
        self.dark_controller = LegacyDarkModeController()

        # Config state
        self.lang = "tr"
        self.hotkey_mod = "ctrl_alt"
        self.schedule_enabled = False
        self.battery_saver_enabled = True
        self.dark_titlebars_enabled = True
        self.hotkeys_enabled = True
        self.last_battery_state = 1
        self.boost_active = False

        # Windows 11 Dark Acrylic / Mica Theme Colors
        self.c_bg = '#1a1a20'          # Flyout zemin
        self.c_row = '#25252e'         # Kontrol satır zemini
        self.c_row_border = '#33333f'  # Satır kenarlık
        self.c_border = '#2e2e38'      # Pencere dış kenarlık
        self.c_cyan = '#00e5ff'        # Windows 11 Canlı Cyan
        self.c_amber = '#fbbf24'       # Gece Işığı Amber
        self.c_text_p = '#ffffff'      # Birincil metin
        self.c_text_s = '#94a3b8'      # İkincil metin

        self.root.overrideredirect(True)
        self.root.attributes('-topmost', True)
        self.root.configure(bg=self.c_bg)

        ico_path = get_resource_path("app_icon.ico")
        if os.path.exists(ico_path):
            try:
                self.root.iconbitmap(ico_path)
            except Exception:
                pass

        # Kompakt Windows 11 Flyout Boyutu
        self.width = 340
        self.height = 345

        self.load_config()
        self.load_icons()
        self.setup_ui()
        self.setup_events()

        apply_fluent_window_style(self.root)

        self.osd = Windows11OSD(self.root)
        self.root.withdraw()

        self.setup_tray()

        threading.Thread(target=self.hotkey_listener_thread, daemon=True).start()
        self.root.after(3000, self.background_checks)
        self.root.after(500, trim_memory)

        if self.dark_titlebars_enabled:
            self.root.after(1000, self.dark_controller.apply_dark_titlebars)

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
                    self.warm_tint = cfg.get('warm_tint', 0)
                    self.lang = cfg.get('language', 'tr')
                    self.hotkey_mod = cfg.get('hotkey_modifier', 'ctrl_alt')
                    self.schedule_enabled = cfg.get('schedule_enabled', False)
                    self.battery_saver_enabled = cfg.get('battery_saver_enabled', True)
                    self.dark_titlebars_enabled = cfg.get('dark_titlebars_enabled', True)
                    self.hotkeys_enabled = cfg.get('hotkeys_enabled', True)
        except Exception:
            pass

    def save_config(self):
        try:
            cfg = {
                'brightness': self.current_brightness,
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
        if os.path.exists(logo_path):
            try:
                im = Image.open(logo_path).resize((18, 18), Image.Resampling.LANCZOS)
                self.logo_img = ImageTk.PhotoImage(im)
            except Exception:
                self.logo_img = None
        else:
            self.logo_img = None

    def setup_ui(self):
        self.outer_border = tk.Frame(self.root, bg=self.c_border, padx=1, pady=1)
        self.outer_border.pack(fill='both', expand=True)

        self.main_container = tk.Frame(self.outer_border, bg=self.c_bg, padx=12, pady=10)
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

        # 3. Alt Eylem Çubuğu (Varsayılan & Çıkış)
        bottom_bar = tk.Frame(self.main_container, bg=self.c_bg)
        bottom_bar.pack(side='bottom', fill='x', pady=(4, 0))

        self.footer_lbl = tk.Label(
            bottom_bar, text=f"Lumina v{APP_VERSION}",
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

    def build_display_tab(self):
        self.frame_display = tk.Frame(self.content_frame, bg=self.c_bg)

        # 2 Satırlı Hızlı Eylem Paneli (Sinema, Ofis, Boost, Dev-C++ Koyu Mod)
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
            command=self.toggle_dark_mode, font_size=8, is_active=False
        )
        self.p_dark.pack(side='left', fill='x', expand=True, padx=(2, 0))

        # --- 1. EKRAN PARLAKLIĞI BARI ---
        row_b = tk.Frame(self.frame_display, bg=self.c_row, padx=8, pady=4, highlightthickness=1, highlightbackground=self.c_row_border)
        row_b.pack(fill='x', pady=2)

        self.icon_b_lbl = tk.Label(row_b, text="☀️", font=("Segoe UI Emoji", 10), fg='#fbbf24', bg=self.c_row, width=2)
        self.icon_b_lbl.pack(side='left', padx=(0, 4))

        self.slider_b = Windows11Bar(
            row_b, min_val=20, max_val=100, initial=self.current_brightness,
            accent_color=self.c_cyan, bg_color=self.c_row,
            command=self.on_slider_change
        )
        self.slider_b.pack(side='left', fill='x', expand=True)

        self.badge_b = tk.Label(row_b, text=f"%{self.current_brightness}", font=("Segoe UI Variable Text", 8, "bold"), fg=self.c_cyan, bg=self.c_row, width=5, anchor='e')
        self.badge_b.pack(side='right')

        # --- 2. SİSTEM SESİ BARI (Windows 11 Birebir) ---
        row_v = tk.Frame(self.frame_display, bg=self.c_row, padx=8, pady=4, highlightthickness=1, highlightbackground=self.c_row_border)
        row_v.pack(fill='x', pady=2)

        self.icon_v_lbl = tk.Label(row_v, text="🔊", font=("Segoe UI Emoji", 10), fg=self.c_cyan, bg=self.c_row, cursor="hand2", width=2)
        self.icon_v_lbl.pack(side='left', padx=(0, 4))
        self.icon_v_lbl.bind("<Button-1>", lambda e: self.toggle_mute())

        self.slider_v = Windows11Bar(
            row_v, min_val=0, max_val=100, initial=self.current_volume,
            accent_color=self.c_cyan, bg_color=self.c_row,
            command=self.on_volume_change
        )
        self.slider_v.pack(side='left', fill='x', expand=True)

        self.badge_v = tk.Label(row_v, text=f"%{self.current_volume}", font=("Segoe UI Variable Text", 8, "bold"), fg=self.c_cyan, bg=self.c_row, width=5, anchor='e')
        self.badge_v.pack(side='right')

        # --- 3. GECE IŞIĞI BARI ---
        row_n = tk.Frame(self.frame_display, bg=self.c_row, padx=8, pady=4, highlightthickness=1, highlightbackground=self.c_row_border)
        row_n.pack(fill='x', pady=2)

        self.icon_n_lbl = tk.Label(row_n, text="🌙", font=("Segoe UI Emoji", 10), fg=self.c_amber, bg=self.c_row, width=2)
        self.icon_n_lbl.pack(side='left', padx=(0, 4))

        self.slider_n = Windows11Bar(
            row_n, min_val=0, max_val=50, initial=self.warm_tint,
            accent_color='#f59e0b', bg_color=self.c_row,
            command=self.on_tint_change
        )
        self.slider_n.pack(side='left', fill='x', expand=True)

        self.badge_n = tk.Label(row_n, text=f"%{self.warm_tint}", font=("Segoe UI Variable Text", 8, "bold"), fg=self.c_amber, bg=self.c_row, width=5, anchor='e')
        self.badge_n.pack(side='right')

        # Kısayol İpucu
        self.tip_lbl = tk.Label(
            self.frame_display,
            text=self.t("hotkey_hint").format(mod=self.get_mod_display_name()),
            font=("Segoe UI", 7), fg='#64748b', bg=self.c_bg,
            wraplength=310, justify='center'
        )
        self.tip_lbl.pack(pady=(4, 0))

    def build_settings_tab(self):
        self.frame_settings = tk.Frame(self.content_frame, bg=self.c_bg)

        # 1. Otomasyon Grubu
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

        # 2. Tercihler (Dil & Kısayollar)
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

        # 3. Güncelleme
        box_up = tk.Frame(self.frame_settings, bg=self.c_row, padx=10, pady=4, highlightthickness=1, highlightbackground=self.c_row_border)
        box_up.pack(fill='x', pady=2)

        u_head = tk.Frame(box_up, bg=self.c_row)
        u_head.pack(fill='x')

        self.lbl_u_title = tk.Label(u_head, text=self.t("version_status"), font=("Segoe UI Variable Text", 8, "bold"), fg=self.c_text_p, bg=self.c_row)
        self.lbl_u_title.pack(side='left')

        self.update_status_lbl = tk.Label(u_head, text=f"v{APP_VERSION} (Güncel)", font=("Segoe UI", 7), fg='#10b981', bg=self.c_row)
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

    def change_hotkey_mod(self, new_mod):
        self.hotkey_mod = new_mod
        self.save_config()
        self.btn_m1.config(bg='#0078d4' if self.hotkey_mod == "ctrl_alt" else '#333344')
        self.btn_m2.config(bg='#0078d4' if self.hotkey_mod == "ctrl_shift" else '#333344')
        self.btn_m3.config(bg='#0078d4' if self.hotkey_mod == "alt_shift" else '#333344')
        self.tip_lbl.config(text=self.t("hotkey_hint").format(mod=self.get_mod_display_name()))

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

        self.chk_st.config(text=self.t("startup"))
        self.chk_sc.config(text=self.t("auto_night"))
        self.chk_bat.config(text=self.t("battery_saver"))
        self.chk_dark_win.config(text=self.t("dark_titlebars"))
        self.lbl_lang_t.config(text=self.t("lang_title"))
        self.lbl_mod_t.config(text=self.t("hotkey_mod_title"))
        self.lbl_u_title.config(text=self.t("version_status"))
        self.btn_chk.set_text(self.t("check_updates"))

        self.btn_lang_tr.config(bg='#0078d4' if self.lang == "tr" else '#333344', font=("Segoe UI", 8, "bold" if self.lang == "tr" else "normal"))
        self.btn_lang_en.config(bg='#0078d4' if self.lang == "en" else '#333344', font=("Segoe UI", 8, "bold" if self.lang == "en" else "normal"))

    def setup_events(self):
        self.root.bind("<FocusOut>", lambda e: self.hide_popup())
        self.root.bind("<Escape>", lambda e: self.hide_popup())
        self.root.bind("<MouseWheel>", self.on_mouse_wheel)

    def on_mouse_wheel(self, event):
        delta = 4 if event.delta > 0 else -4
        new_val = max(20, min(100, self.current_brightness + delta))
        self.slider_b.set(new_val)
        self.on_slider_change(new_val)

    def on_slider_change(self, val):
        val = int(val)
        self.current_brightness = val
        self.badge_b.config(text=f"%{val}")
        apply_gamma(self.current_brightness, self.warm_tint)
        self.save_config()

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
        apply_gamma(self.current_brightness, self.warm_tint)
        self.save_config()

    def toggle_mute(self):
        muted = self.audio.toggle_mute()
        if muted:
            self.badge_v.config(text="Sessiz", fg='#f87171')
            self.icon_v_lbl.config(text="🔇", fg='#f87171')
            self.osd.show(self.t("osd_mute"), 0, icon="🔇", bar_color="#ef4444")
        else:
            vol = self.audio.get_volume()
            self.badge_v.config(text=f"%{vol}", fg=self.c_cyan)
            self.icon_v_lbl.config(text="🔊", fg=self.c_cyan)
            self.slider_v.set(vol)
            self.osd.show(self.t("osd_volume"), vol, icon="🔊", bar_color="#00e5ff")

    def toggle_dark_mode(self):
        """Dev-C++ ve eski uygulamalar için donanımsal akıllı koyu modu açar / kapatır"""
        is_dark = self.dark_controller.toggle()
        self.p_dark.set_active(is_dark)
        if is_dark:
            self.osd.show(self.t("osd_dark_on"), 100, icon="🌗", bar_color="#00e5ff")
        else:
            self.osd.show(self.t("osd_dark_off"), 0, icon="☀️", bar_color="#10b981")

    def toggle_dark_titlebars(self):
        self.dark_titlebars_enabled = self.dark_win_var.get()
        self.save_config()
        if self.dark_titlebars_enabled:
            self.dark_controller.apply_dark_titlebars()

    def set_preset(self, b_val, tint_val, vol_val=None, preset_name=None):
        self.slider_b.set(b_val)
        self.on_slider_change(b_val)
        self.slider_n.set(tint_val)
        self.on_tint_change(tint_val)
        if vol_val is not None:
            self.slider_v.set(vol_val)
            self.on_volume_change(vol_val)

        self.p_cinema.set_active(preset_name == "cinema")
        self.p_office.set_active(preset_name == "office")
        self.p_boost.set_active(preset_name == "boost")

    def apply_boost_mode(self):
        self.boost_active = not self.boost_active
        if self.boost_active:
            self.set_preset(100, 0, 100, "boost")
            self.osd.show(self.t("osd_boost"), 100, icon="⚡", bar_color="#00e5ff")
        else:
            self.set_preset(100, 0, 50, None)
            self.p_boost.set_active(False)

    def reset_all(self):
        """Varsayılan ayarlara (%100 saf doğal donanım ekranı) anında döndürür."""
        self.boost_active = False
        self.current_brightness = 100
        self.warm_tint = 0

        # Donanımsal koyu modu kapat
        if self.dark_controller.is_active:
            self.dark_controller.set_dark_mode(False)
            self.p_dark.set_active(False)

        # Donanımı 1:1 fabrika lineer rampasına kilitler
        restore_to_factory_defaults()

        # Kaydırıcı ve rozetleri güncelle
        self.slider_b.set(100)
        self.badge_b.config(text="%100")

        self.slider_n.set(0)
        self.badge_n.config(text="%0")

        if self.audio.is_muted():
            self.audio.toggle_mute()
        cur_v = self.audio.get_volume()
        self.slider_v.set(cur_v)
        self.badge_v.config(text=f"%{cur_v}", fg=self.c_cyan)
        self.icon_v_lbl.config(text="🔊", fg=self.c_cyan)

        self.p_cinema.set_active(False)
        self.p_office.set_active(False)
        self.p_boost.set_active(False)

        self.save_config()
        self.osd.show(self.t("osd_reset"), 100, icon="☀️", bar_color="#10b981")

    def toggle_startup(self):
        set_startup(self.start_var.get())

    def toggle_schedule(self):
        self.schedule_enabled = self.sched_var.get()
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
                    tag = data.get("tag_name", "").replace("v", "")
                    if tag and tag > APP_VERSION:
                        self.root.after(0, lambda: self.update_status_lbl.config(text=f"{self.t('update_available')} (v{tag})", fg='#fbbf24'))
                    else:
                        self.root.after(0, lambda: self.update_status_lbl.config(text=self.t("latest"), fg='#10b981'))
            except Exception:
                self.root.after(0, lambda: self.update_status_lbl.config(text=self.t("conn_error"), fg='#94a3b8'))
        threading.Thread(target=worker, daemon=True).start()

    # --- Global Hotkey Listener ---
    def hotkey_listener_thread(self):
        VK_CONTROL = 0x11
        VK_MENU = 0x12   # Alt
        VK_SHIFT = 0x10  # Shift
        VK_UP = 0x26
        VK_DOWN = 0x28
        VK_LEFT = 0x25
        VK_RIGHT = 0x27
        VK_N = 0x4E
        VK_B = 0x42      # B (Boost)
        VK_M = 0x4D      # M (Mute)
        VK_D = 0x44      # D (Dev-C++ Koyu Mod)

        while True:
            time.sleep(0.06)
            if not self.hotkeys_enabled:
                continue

            ctrl = (user32.GetAsyncKeyState(VK_CONTROL) & 0x8000) != 0
            alt = (user32.GetAsyncKeyState(VK_MENU) & 0x8000) != 0
            shift = (user32.GetAsyncKeyState(VK_SHIFT) & 0x8000) != 0

            mod_match = False
            if self.hotkey_mod == "ctrl_alt":
                mod_match = ctrl and alt
            elif self.hotkey_mod == "ctrl_shift":
                mod_match = ctrl and shift
            elif self.hotkey_mod == "alt_shift":
                mod_match = alt and shift

            if mod_match:
                if (user32.GetAsyncKeyState(VK_UP) & 0x8000) != 0:
                    new_val = min(100, self.current_brightness + 5)
                    self.root.after(0, lambda v=new_val: self.apply_hotkey_brightness(v))
                    time.sleep(0.14)
                elif (user32.GetAsyncKeyState(VK_DOWN) & 0x8000) != 0:
                    new_val = max(20, self.current_brightness - 5)
                    self.root.after(0, lambda v=new_val: self.apply_hotkey_brightness(v))
                    time.sleep(0.14)
                elif (user32.GetAsyncKeyState(VK_RIGHT) & 0x8000) != 0:
                    cur_v = self.audio.get_volume()
                    new_v = min(100, cur_v + 5)
                    self.root.after(0, lambda v=new_v: self.apply_hotkey_volume(v))
                    time.sleep(0.14)
                elif (user32.GetAsyncKeyState(VK_LEFT) & 0x8000) != 0:
                    cur_v = self.audio.get_volume()
                    new_v = max(0, cur_v - 5)
                    self.root.after(0, lambda v=new_v: self.apply_hotkey_volume(v))
                    time.sleep(0.14)
                elif (user32.GetAsyncKeyState(VK_D) & 0x8000) != 0:
                    self.root.after(0, self.toggle_dark_mode)
                    time.sleep(0.3)
                elif (user32.GetAsyncKeyState(VK_B) & 0x8000) != 0:
                    self.root.after(0, self.apply_boost_mode)
                    time.sleep(0.3)
                elif (user32.GetAsyncKeyState(VK_M) & 0x8000) != 0:
                    self.root.after(0, self.toggle_mute)
                    time.sleep(0.3)
                elif (user32.GetAsyncKeyState(VK_N) & 0x8000) != 0:
                    new_tint = 30 if self.warm_tint == 0 else 0
                    self.root.after(0, lambda t=new_tint: self.apply_hotkey_tint(t))
                    time.sleep(0.3)

    def apply_hotkey_brightness(self, val):
        self.slider_b.set(val)
        self.on_slider_change(val)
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

    # --- Arka Plan Otomasyon & Batarya ---
    def background_checks(self):
        try:
            if self.battery_saver_enabled:
                ac_line, _ = get_battery_status()
                if ac_line == 0 and self.last_battery_state == 1:
                    if self.current_brightness > 50:
                        self.slider_b.set(50)
                        self.on_slider_change(50)
                        self.osd.show(self.t("osd_battery"), 50, icon="🔋", bar_color="#fbbf24")
                self.last_battery_state = ac_line

            if self.schedule_enabled:
                cur_hour = time.localtime().tm_hour
                is_night = (cur_hour >= 20 or cur_hour < 8)
                if is_night and self.warm_tint == 0:
                    self.slider_b.set(40)
                    self.on_slider_change(40)
                    self.slider_n.set(25)
                    self.on_tint_change(25)
                elif not is_night and self.warm_tint > 0:
                    self.slider_b.set(100)
                    self.on_slider_change(100)
                    self.slider_n.set(0)
                    self.on_tint_change(0)
        except Exception:
            pass

        self.root.after(30000, self.background_checks)

    def show_popup(self):
        _, _, right, bottom = get_work_area()
        x = right - self.width - 12
        y = bottom - self.height - 12

        self.root.geometry(f"{self.width}x{self.height}+{x}+{y}")
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()
        self.is_visible = True

    def hide_popup(self):
        if self.is_visible:
            self.root.withdraw()
            self.is_visible = False
            self.root.after(100, trim_memory)

    def toggle_popup(self):
        if self.is_visible:
            self.hide_popup()
        else:
            self.show_popup()

    def setup_tray(self):
        ico_path = get_resource_path("app_icon.ico")
        if os.path.exists(ico_path):
            try:
                tray_img = Image.open(ico_path)
            except Exception:
                tray_img = Image.new("RGB", (64, 64), (0, 120, 212))
        else:
            tray_img = Image.new("RGB", (64, 64), (0, 120, 212))

        menu = pystray.Menu(
            pystray.MenuItem(self.t("tray_open"), lambda: self.root.after(0, self.toggle_popup), default=True),
            pystray.MenuItem("Dev-C++ Koyu Mod 🌗", lambda: self.root.after(0, self.toggle_dark_mode)),
            pystray.MenuItem("Film & Boost ⚡", lambda: self.root.after(0, self.apply_boost_mode)),
            pystray.MenuItem("Sinema / Gece 🌙", lambda: self.root.after(0, lambda: self.set_preset(30, 25, 75, "cinema"))),
            pystray.MenuItem(self.t("btn_reset"), lambda: self.root.after(0, self.reset_all)),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(self.t("btn_quit"), lambda: self.root.after(0, self.quit_app))
        )
        self.tray_icon = pystray.Icon(
            APP_NAME,
            tray_img,
            f"{APP_NAME} - Ekran & Ses Merkezi",
            menu=menu
        )
        threading.Thread(target=self.tray_icon.run, daemon=True).start()

    def quit_app(self):
        self.dark_controller.cleanup()
        restore_to_factory_defaults()
        if hasattr(self, 'tray_icon'):
            self.tray_icon.stop()
        self.root.destroy()
        sys.exit(0)


def main():
    root = tk.Tk()
    app = LuminaApp(root)
    apply_gamma(app.current_brightness, app.warm_tint)
    try:
        root.mainloop()
    finally:
        app.dark_controller.cleanup()
        restore_to_factory_defaults()

if __name__ == '__main__':
    main()
