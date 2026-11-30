import sys
import os
import threading
import time
import json
import gc
import winreg
import webbrowser
import urllib.request
import ctypes
from ctypes import wintypes
import tkinter as tk
from PIL import Image, ImageDraw, ImageTk
import pystray

# Pycaw Audio Kontrolü
try:
    from pycaw.pycaw import AudioUtilities
    HAS_AUDIO = True
except Exception:
    HAS_AUDIO = False

APP_NAME = "Lumina"
APP_VERSION = "3.2.0"
APP_AUTHOR = "Kayra"
GITHUB_REPO = "kayra/Lumina"
REG_RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
CONFIG_FILE = os.path.join(os.environ.get('LOCALAPPDATA', os.path.expanduser('~')), 'Lumina_config.json')

# --- Çoklu Dil Sözlüğü (i18n) ---
STRINGS = {
    "tr": {
        "tab_display": " Kontrol Merkezi",
        "tab_settings": " Gelişmiş Ayarlar",
        "p_cinema": "Sinema (%30)",
        "p_office": "Ofis (%60)",
        "p_boost": "Film & Boost ⚡",
        "brightness": "Ekran Parlaklığı",
        "night_light": "Gece Işığı (Mavi Işık)",
        "volume": "Sistem Sesi",
        "boost_btn": "⚡ Ses Takviyesi (Boost)",
        "hotkey_hint": "{mod} + Yukarı/Aşağı: Parlaklık | Sağ/Sol: Ses | B: Boost | M: Mute",
        "btn_reset": "Varsayılan",
        "btn_quit": "Çıkış",
        "startup": "Windows ile Otomatik Başlat",
        "auto_night": "Otomatik Gece Modu (20:00 - 08:00)",
        "battery_saver": "Pilde Otomatik Parlaklık Kıs (%50)",
        "lang_title": "Arayüz Dili (Language):",
        "hotkey_mod_title": "Kısayol Tuş Kombinasyonu:",
        "version_status": "Sürüm Durumu",
        "check_updates": "Güncellemeleri Denetle",
        "checking": "Denetleniyor...",
        "latest": "En son sürümdesiniz ✓",
        "update_available": "Yeni Sürüm Mevcut!",
        "conn_error": "Bağlantı kurulamadı",
        "osd_brightness": "Ekran Parlaklığı",
        "osd_volume": "Sistem Sesi",
        "osd_mute": "Sessiz",
        "osd_boost": "⚡ Ses Boost Aktif",
        "osd_night_on": "Gece Işığı Açık",
        "osd_night_off": "Gece Işığı Kapalı",
        "osd_reset": "Lumina Sıfırlandı",
        "osd_battery": "Pil Tasarruf Modu (%50)",
        "tray_open": "Lumina Aç / Gizle",
        "footer": "Lumina v{ver} Pro • Ekran & Ses Merkezi"
    },
    "en": {
        "tab_display": " Control Center",
        "tab_settings": " Advanced Settings",
        "p_cinema": "Cinema (30%)",
        "p_office": "Office (60%)",
        "p_boost": "Movie & Boost ⚡",
        "brightness": "Screen Brightness",
        "night_light": "Night Light (Blue Filter)",
        "volume": "Master Volume",
        "boost_btn": "⚡ Volume Booster",
        "hotkey_hint": "{mod} + Up/Down: Brightness | Left/Right: Volume | B: Boost | M: Mute",
        "btn_reset": "Reset All",
        "btn_quit": "Exit",
        "startup": "Launch on Windows Startup",
        "auto_night": "Auto Night Mode (20:00 - 08:00)",
        "battery_saver": "Battery Saver Auto-Dim (50%)",
        "lang_title": "Language:",
        "hotkey_mod_title": "Hotkey Modifier Combination:",
        "version_status": "Version Status",
        "check_updates": "Check for Updates",
        "checking": "Checking...",
        "latest": "You are on the latest version ✓",
        "update_available": "New Version Available!",
        "conn_error": "Connection failed",
        "osd_brightness": "Screen Brightness",
        "osd_volume": "Master Volume",
        "osd_mute": "Muted",
        "osd_boost": "⚡ Volume Boost Active",
        "osd_night_on": "Night Light ON",
        "osd_night_off": "Night Light OFF",
        "osd_reset": "Lumina Reset",
        "osd_battery": "Battery Saver Mode (50%)",
        "tray_open": "Open / Hide Lumina",
        "footer": "Lumina v{ver} Pro • Display & Audio Center"
    }
}

def get_resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), relative_path)

# --- Win32 & Kernel32 & Psapi API ---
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

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
kernel32 = ctypes.windll.kernel32
psapi = ctypes.windll.psapi

_reusable_ramp = RAMP()
original_ramp = RAMP()
has_original_ramp = False

hdc_init = user32.GetDC(0)
if hdc_init:
    try:
        if gdi32.GetDeviceGammaRamp(hdc_init, ctypes.byref(original_ramp)):
            has_original_ramp = True
    finally:
        user32.ReleaseDC(0, hdc_init)

def trim_memory():
    try:
        gc.collect()
        current_process = kernel32.GetCurrentProcess()
        psapi.EmptyWorkingSet(current_process)
    except Exception:
        pass

def apply_gamma(brightness_percent, warm_tint_percent=0):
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

def restore_brightness():
    hdc = user32.GetDC(0)
    if hdc:
        try:
            if has_original_ramp:
                gdi32.SetDeviceGammaRamp(hdc, ctypes.byref(original_ramp))
            else:
                apply_gamma(100, 0)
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


# --- Ses Kontrol Yardımcısı (Core Audio) ---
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
                return int(round(self.vol_endpoint.GetMasterVolumeLevelScalar() * 100))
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
                return True
        except Exception:
            pass
        return False

    def is_muted(self):
        try:
            if self.vol_endpoint:
                return bool(self.vol_endpoint.GetMute())
        except Exception:
            pass
        return False

    def toggle_mute(self):
        try:
            if self.vol_endpoint:
                muted = not self.is_muted()
                self.vol_endpoint.SetMute(muted, None)
                return muted
        except Exception:
            pass
        return False


# --- Vektörel İkon Çizici ---
def draw_vector_icon(icon_type, size=20, color="#ffffff"):
    scale = 4
    canvas_size = size * scale
    img = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx, cy = canvas_size / 2, canvas_size / 2

    if icon_type == "sun":
        r = 14 * scale / 2
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color)
        ray_len = 5 * scale
        gap = 10 * scale
        width = int(2.2 * scale)
        angles = [
            (cx, cy - gap - ray_len, cx, cy - gap),
            (cx, cy + gap, cx, cy + gap + ray_len),
            (cx - gap - ray_len, cy, cx - gap, cy),
            (cx + gap, cy, cx + gap + ray_len, cy),
            (cx - 0.7*(gap+ray_len), cy - 0.7*(gap+ray_len), cx - 0.7*gap, cy - 0.7*gap),
            (cx + 0.7*gap, cy + 0.7*gap, cx + 0.7*(gap+ray_len), cy + 0.7*(gap+ray_len)),
            (cx - 0.7*(gap+ray_len), cy + 0.7*(gap+ray_len), cx - 0.7*gap, cy + 0.7*gap),
            (cx + 0.7*gap, cy - 0.7*gap, cx + 0.7*(gap+ray_len), cy - 0.7*(gap+ray_len)),
        ]
        for x1, y1, x2, y2 in angles:
            draw.line((x1, y1, x2, y2), fill=color, width=width)

    elif icon_type == "speaker":
        # Hoparlör İkonu
        draw.polygon([(cx - 10*scale, cy - 4*scale), (cx - 5*scale, cy - 4*scale),
                      (cx + 2*scale, cy - 9*scale), (cx + 2*scale, cy + 9*scale),
                      (cx - 5*scale, cy + 4*scale), (cx - 10*scale, cy + 4*scale)], fill=color)
        # Ses Dalgaları
        bbox1 = (cx - 5*scale, cy - 7*scale, cx + 9*scale, cy + 7*scale)
        draw.arc(bbox1, start=-40, end=40, fill=color, width=int(2*scale))
        bbox2 = (cx - 8*scale, cy - 12*scale, cx + 14*scale, cy + 12*scale)
        draw.arc(bbox2, start=-40, end=40, fill=color, width=int(2*scale))

    elif icon_type == "speaker_mute":
        draw.polygon([(cx - 10*scale, cy - 4*scale), (cx - 5*scale, cy - 4*scale),
                      (cx + 2*scale, cy - 9*scale), (cx + 2*scale, cy + 9*scale),
                      (cx - 5*scale, cy + 4*scale), (cx - 10*scale, cy + 4*scale)], fill=color)
        # Çarpı X
        draw.line([(cx + 5*scale, cy - 4*scale), (cx + 12*scale, cy + 4*scale)], fill='#f87171', width=int(2.4*scale))
        draw.line([(cx + 5*scale, cy + 4*scale), (cx + 12*scale, cy - 4*scale)], fill='#f87171', width=int(2.4*scale))

    elif icon_type == "moon":
        r = 12 * scale
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color)
        draw.ellipse((cx - r * 0.4, cy - r * 1.1, cx + r * 1.4, cy + r * 0.7), fill=(0, 0, 0, 0))

    elif icon_type == "gear":
        draw.ellipse((cx - 10*scale, cy - 10*scale, cx + 10*scale, cy + 10*scale), outline=color, width=int(3*scale))
        draw.ellipse((cx - 4*scale, cy - 4*scale, cx + 4*scale, cy + 4*scale), fill=color)

    elif icon_type == "display":
        draw.rounded_rectangle([(cx - 12*scale, cy - 9*scale), (cx + 12*scale, cy + 6*scale)], radius=3*scale, outline=color, width=int(2*scale))
        draw.line([(cx, cy + 6*scale), (cx, cy + 11*scale)], fill=color, width=int(2*scale))
        draw.line([(cx - 6*scale, cy + 11*scale), (cx + 6*scale, cy + 11*scale)], fill=color, width=int(2*scale))

    elif icon_type == "reset":
        bbox = (cx - 12*scale, cy - 12*scale, cx + 12*scale, cy + 12*scale)
        draw.arc(bbox, start=45, end=320, fill=color, width=int(2.4 * scale))
        tip_x = cx + 8 * scale
        tip_y = cy - 9 * scale
        points = [(tip_x, tip_y - 6 * scale), (tip_x + 6 * scale, tip_y), (tip_x, tip_y + 6 * scale)]
        draw.polygon(points, fill=color)

    elif icon_type == "power":
        r = 11 * scale
        bbox = (cx - r, cy - r + 3*scale, cx + r, cy + r + 3*scale)
        draw.arc(bbox, start=135, end=405, fill=color, width=int(2.4 * scale))
        draw.line((cx, cy - 11 * scale, cx, cy - 1 * scale), fill=color, width=int(2.4 * scale))

    res = img.resize((size, size), Image.Resampling.LANCZOS)
    del img, draw
    return res

def create_tray_icon():
    ico_path = get_resource_path("app_icon.ico")
    if os.path.exists(ico_path):
        try:
            return Image.open(ico_path)
        except Exception:
            pass
    return draw_vector_icon("sun", size=64, color="#0078d4")


# --- Fluent Buton ---
class FluentButton(tk.Frame):
    def __init__(self, parent, text, icon_img=None, command=None, bg='#21212b', hover_bg='#2b2b38',
                 active_bg='#38384a', fg='#e4e4e7', hover_fg='#ffffff', border_color='#2d2d3a',
                 font_size=9, bold=False, **kwargs):
        super().__init__(parent, bg=border_color, padx=1, pady=1, **kwargs)
        self.command = command
        self.bg_color = bg
        self.hover_bg = hover_bg
        self.active_bg = active_bg
        self.fg_color = fg
        self.hover_fg = hover_fg
        self.border_color = border_color

        self.inner = tk.Frame(self, bg=self.bg_color, cursor="hand2")
        self.inner.pack(fill='both', expand=True)

        self.icon_label = None
        if icon_img:
            self.icon_label = tk.Label(self.inner, image=icon_img, bg=self.bg_color, cursor="hand2")
            self.icon_label.image = icon_img
            self.icon_label.pack(side='left', padx=(8, 4), pady=6)

        self.text_label = tk.Label(
            self.inner,
            text=text,
            font=("Segoe UI Variable Text", font_size, "bold" if bold else "normal"),
            fg=self.fg_color,
            bg=self.bg_color,
            cursor="hand2"
        )
        self.text_label.pack(side='left', padx=(6 if not icon_img else 2, 10), pady=6)

        for w in (self, self.inner, self.text_label) + ((self.icon_label,) if self.icon_label else ()):
            w.bind("<Enter>", self._on_enter)
            w.bind("<Leave>", self._on_leave)
            w.bind("<Button-1>", self._on_press)
            w.bind("<ButtonRelease-1>", self._on_release)

    def set_text(self, new_text):
        self.text_label.config(text=new_text)

    def set_icon(self, new_img):
        if self.icon_label and new_img:
            self.icon_label.config(image=new_img)
            self.icon_label.image = new_img

    def _on_enter(self, e):
        self.config(bg='#454558')
        self.inner.config(bg=self.hover_bg)
        self.text_label.config(bg=self.hover_bg, fg=self.hover_fg)
        if self.icon_label:
            self.icon_label.config(bg=self.hover_bg)

    def _on_leave(self, e):
        self.config(bg=self.border_color)
        self.inner.config(bg=self.bg_color)
        self.text_label.config(bg=self.bg_color, fg=self.fg_color)
        if self.icon_label:
            self.icon_label.config(bg=self.bg_color)

    def _on_press(self, e):
        self.inner.config(bg=self.active_bg)
        self.text_label.config(bg=self.active_bg)
        if self.icon_label:
            self.icon_label.config(bg=self.active_bg)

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
        self.window.attributes('-alpha', 0.94)
        self.window.configure(bg='#181822')
        self.window.withdraw()

        self.width = 250
        self.height = 56
        self.hide_timer = None

        border = tk.Frame(self.window, bg='#2a2a3a', padx=1, pady=1)
        border.pack(fill='both', expand=True)

        card = tk.Frame(border, bg='#181822', padx=14, pady=8)
        card.pack(fill='both', expand=True)

        top_row = tk.Frame(card, bg='#181822')
        top_row.pack(fill='x')

        self.icon_lbl = tk.Label(top_row, text="☀️", font=("Segoe UI Emoji", 11), fg='#38bdf8', bg='#181822')
        self.icon_lbl.pack(side='left')

        self.text_lbl = tk.Label(top_row, text="Parlaklık", font=("Segoe UI Variable Text", 9, "bold"), fg='#ffffff', bg='#181822')
        self.text_lbl.pack(side='left', padx=(6, 0))

        self.val_lbl = tk.Label(top_row, text="%100", font=("Segoe UI Variable Text", 9, "bold"), fg='#818cf8', bg='#181822')
        self.val_lbl.pack(side='right')

        self.bar_bg = tk.Frame(card, bg='#272738', height=6)
        self.bar_bg.pack(fill='x', pady=(6, 0))
        self.bar_bg.pack_propagate(False)

        self.bar_fill = tk.Frame(self.bar_bg, bg='#0078d4', width=200, height=6)
        self.bar_fill.place(x=0, y=0, relheight=1.0)

    def show(self, text, val_percent, icon="☀️", bar_color="#0078d4"):
        sw = self.window.winfo_screenwidth()
        sh = self.window.winfo_screenheight()
        x = (sw - self.width) // 2
        y = sh - self.height - 75

        self.window.geometry(f"{self.width}x{self.height}+{x}+{y}")
        self.text_lbl.config(text=text)
        self.val_lbl.config(text=f"%{val_percent}")
        self.icon_lbl.config(text=icon)
        self.bar_fill.config(bg=bar_color)

        rel_w = max(0.05, min(1.0, val_percent / 100.0))
        self.bar_fill.place(x=0, y=0, relwidth=rel_w, relheight=1.0)

        self.window.deiconify()
        self.window.lift()

        if self.hide_timer:
            self.window.after_cancel(self.hide_timer)
        self.hide_timer = self.window.after(1400, self.window.withdraw)


# --- Ana Lumina v3.2 Ekran & Ses Merkezi ---
class LuminaApp:
    def __init__(self, root):
        self.root = root
        self.is_visible = False
        self.current_brightness = 100
        self.warm_tint = 0
        self.active_tab = "display"

        # Ses Kontrolcüsü
        self.audio = AudioController()
        self.current_volume = self.audio.get_volume()

        # Ayar Değişkenleri
        self.lang = "tr"
        self.hotkey_mod = "ctrl_alt"
        self.schedule_enabled = False
        self.battery_saver_enabled = True
        self.hotkeys_enabled = True
        self.last_battery_state = 1

        self.c_bg = '#0e0e12'
        self.c_surface = '#181820'
        self.c_border = '#262634'
        self.c_card = '#1c1c26'
        self.c_accent = '#0078d4'
        self.c_text_p = '#f4f4f8'
        self.c_text_s = '#8e8e9f'

        self.root.overrideredirect(True)
        self.root.attributes('-topmost', True)
        self.root.configure(bg=self.c_bg)

        ico_path = get_resource_path("app_icon.ico")
        if os.path.exists(ico_path):
            try:
                self.root.iconbitmap(ico_path)
            except Exception:
                pass

        self.width = 360
        self.height = 550

        self.load_config()
        self.load_icons()
        self.setup_ui()
        self.setup_events()

        self.osd = Windows11OSD(self.root)

        self.root.withdraw()
        self.tray_image = create_tray_icon()
        self.setup_tray()

        threading.Thread(target=self.hotkey_listener_thread, daemon=True).start()
        self.root.after(3000, self.background_checks)
        self.root.after(500, trim_memory)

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
                'hotkeys_enabled': self.hotkeys_enabled
            }
            with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(cfg, f)
        except Exception:
            pass

    def load_icons(self):
        self.icon_display_tab = ImageTk.PhotoImage(draw_vector_icon("display", size=15, color="#00a4ef"))
        self.icon_settings_tab = ImageTk.PhotoImage(draw_vector_icon("gear", size=15, color="#00a4ef"))
        self.icon_sun = ImageTk.PhotoImage(draw_vector_icon("sun", size=16, color="#fbbf24"))
        self.icon_moon = ImageTk.PhotoImage(draw_vector_icon("moon", size=15, color="#fb923c"))
        self.icon_speaker = ImageTk.PhotoImage(draw_vector_icon("speaker", size=15, color="#38bdf8"))
        self.icon_speaker_mute = ImageTk.PhotoImage(draw_vector_icon("speaker_mute", size=15, color="#f87171"))
        self.icon_reset = ImageTk.PhotoImage(draw_vector_icon("reset", size=14, color="#a5b4fc"))
        self.icon_power = ImageTk.PhotoImage(draw_vector_icon("power", size=14, color="#f87171"))

        logo_path = get_resource_path("logo.png")
        if os.path.exists(logo_path):
            try:
                im = Image.open(logo_path).resize((24, 24), Image.Resampling.LANCZOS)
                self.logo_header = ImageTk.PhotoImage(im)
            except Exception:
                self.logo_header = ImageTk.PhotoImage(draw_vector_icon("sun", size=22, color="#0078d4"))
        else:
            self.logo_header = ImageTk.PhotoImage(draw_vector_icon("sun", size=22, color="#0078d4"))

    def setup_ui(self):
        self.outer_border = tk.Frame(self.root, bg=self.c_border, padx=1, pady=1)
        self.outer_border.pack(fill='both', expand=True)

        self.card = tk.Frame(self.outer_border, bg=self.c_surface)
        self.card.pack(fill='both', expand=True, padx=1, pady=1)

        # 1. Başlık Çubuğu
        header = tk.Frame(self.card, bg=self.c_surface)
        header.pack(fill='x', padx=16, pady=(14, 10))

        logo_lbl = tk.Label(header, image=self.logo_header, bg=self.c_surface)
        logo_lbl.pack(side='left', padx=(0, 8))

        title_lbl = tk.Label(
            header,
            text=f"{APP_NAME} Control Center",
            font=("Segoe UI Variable Display", 11, "bold"),
            fg=self.c_text_p,
            bg=self.c_surface
        )
        title_lbl.pack(side='left')

        badge_container = tk.Frame(header, bg='#1e293b', padx=8, pady=2)
        badge_container.pack(side='right')

        self.badge_lbl = tk.Label(
            badge_container,
            text=f"☀️ %{self.current_brightness}  🔊 %{self.current_volume}",
            font=("Segoe UI Variable Text", 9, "bold"),
            fg='#38bdf8',
            bg='#1e293b'
        )
        self.badge_lbl.pack()

        # 2. Sekmeler (Tabs)
        tab_bar = tk.Frame(self.card, bg='#13131a', padx=2, pady=2)
        tab_bar.pack(fill='x', padx=16, pady=(0, 10))

        self.tab_btn_display = tk.Button(
            tab_bar, text=self.t("tab_display"), image=self.icon_display_tab, compound='left',
            font=("Segoe UI Variable Text", 9, "bold"), fg='#ffffff', bg='#222230',
            activebackground='#2a2a3c', activeforeground='#ffffff', bd=0, cursor="hand2", pady=5,
            command=lambda: self.switch_tab("display")
        )
        self.tab_btn_display.pack(side='left', fill='x', expand=True, padx=(0, 2))

        self.tab_btn_settings = tk.Button(
            tab_bar, text=self.t("tab_settings"), image=self.icon_settings_tab, compound='left',
            font=("Segoe UI Variable Text", 9), fg='#8e8e9f', bg='#13131a',
            activebackground='#222230', activeforeground='#ffffff', bd=0, cursor="hand2", pady=5,
            command=lambda: self.switch_tab("settings")
        )
        self.tab_btn_settings.pack(side='right', fill='x', expand=True, padx=(2, 0))

        # 3. İçerik Kapsayıcısı
        self.content_frame = tk.Frame(self.card, bg=self.c_surface)
        self.content_frame.pack(fill='both', expand=True, padx=16)

        self.build_display_tab()
        self.build_settings_tab()
        self.switch_tab("display")

        # 4. Alt Bilgi
        self.footer_lbl = tk.Label(
            self.card,
            text=self.t("footer").format(ver=APP_VERSION),
            font=("Segoe UI", 7),
            fg='#606072',
            bg=self.c_surface
        )
        self.footer_lbl.pack(side='bottom', pady=(0, 8))

    def build_display_tab(self):
        self.frame_display = tk.Frame(self.content_frame, bg=self.c_surface)

        # Ön Ayarlar
        presets_box = tk.Frame(self.frame_display, bg=self.c_surface)
        presets_box.pack(fill='x', pady=(0, 8))

        self.p_cinema = FluentButton(presets_box, text=self.t("p_cinema"), command=lambda: self.set_preset(30, 25, 75), font_size=8)
        self.p_cinema.pack(side='left', fill='x', expand=True, padx=(0, 2))

        self.p_office = FluentButton(presets_box, text=self.t("p_office"), command=lambda: self.set_preset(60, 10, 50), font_size=8)
        self.p_office.pack(side='left', fill='x', expand=True, padx=(2, 2))

        self.p_boost = FluentButton(presets_box, text=self.t("p_boost"), command=self.apply_boost_mode, font_size=8, bold=True, fg='#38bdf8')
        self.p_boost.pack(side='right', fill='x', expand=True, padx=(2, 0))

        # 1. PARLAKLIK KARTI
        b_box = tk.Frame(self.frame_display, bg=self.c_card, padx=10, pady=7)
        b_box.pack(fill='x', pady=3)

        b_head = tk.Frame(b_box, bg=self.c_card)
        b_head.pack(fill='x')

        b_icon = tk.Label(b_head, image=self.icon_sun, bg=self.c_card)
        b_icon.pack(side='left', padx=(0, 6))

        self.b_title_lbl = tk.Label(b_head, text=self.t("brightness"), font=("Segoe UI Variable Text", 9, "bold"), fg=self.c_text_p, bg=self.c_card)
        self.b_title_lbl.pack(side='left')

        self.b_val_lbl = tk.Label(b_head, text=f"%{self.current_brightness}", font=("Segoe UI Variable Text", 8, "bold"), fg='#38bdf8', bg=self.c_card)
        self.b_val_lbl.pack(side='right')

        self.slider = tk.Scale(
            b_box, from_=20, to=100, orient='horizontal', showvalue=False,
            bg=self.c_card, fg=self.c_text_p, activebackground='#0078d4',
            troughcolor='#262634', highlightthickness=0, bd=0, sliderrelief='flat',
            sliderlength=18, width=12, cursor="hand2", command=self.on_slider_change
        )
        self.slider.set(self.current_brightness)
        self.slider.pack(fill='x', pady=(3, 0))

        # 2. SİSTEM SESİ KARTI
        vol_box = tk.Frame(self.frame_display, bg=self.c_card, padx=10, pady=7)
        vol_box.pack(fill='x', pady=3)

        v_head = tk.Frame(vol_box, bg=self.c_card)
        v_head.pack(fill='x')

        self.v_icon_btn = tk.Label(v_head, image=self.icon_speaker, bg=self.c_card, cursor="hand2")
        self.v_icon_btn.pack(side='left', padx=(0, 6))
        self.v_icon_btn.bind("<Button-1>", lambda e: self.toggle_mute())

        self.v_title_lbl = tk.Label(v_head, text=self.t("volume"), font=("Segoe UI Variable Text", 9, "bold"), fg=self.c_text_p, bg=self.c_card)
        self.v_title_lbl.pack(side='left')

        self.v_val_lbl = tk.Label(v_head, text=f"%{self.current_volume}", font=("Segoe UI Variable Text", 8, "bold"), fg='#38bdf8', bg=self.c_card)
        self.v_val_lbl.pack(side='right')

        self.vol_slider = tk.Scale(
            vol_box, from_=0, to=100, orient='horizontal', showvalue=False,
            bg=self.c_card, fg=self.c_text_p, activebackground='#0078d4',
            troughcolor='#262634', highlightthickness=0, bd=0, sliderrelief='flat',
            sliderlength=18, width=12, cursor="hand2", command=self.on_volume_change
        )
        self.vol_slider.set(self.current_volume)
        self.vol_slider.pack(fill='x', pady=(3, 0))

        # 3. GECE IŞIĞI KARTI
        tint_box = tk.Frame(self.frame_display, bg=self.c_card, padx=10, pady=7)
        tint_box.pack(fill='x', pady=3)

        t_head = tk.Frame(tint_box, bg=self.c_card)
        t_head.pack(fill='x')

        t_icon = tk.Label(t_head, image=self.icon_moon, bg=self.c_card)
        t_icon.pack(side='left', padx=(0, 6))

        self.t_title_lbl = tk.Label(t_head, text=self.t("night_light"), font=("Segoe UI Variable Text", 9), fg=self.c_text_p, bg=self.c_card)
        self.t_title_lbl.pack(side='left')

        self.tint_val_lbl = tk.Label(t_head, text=f"%{self.warm_tint}", font=("Segoe UI Variable Text", 8, "bold"), fg='#fb923c', bg=self.c_card)
        self.tint_val_lbl.pack(side='right')

        self.tint_slider = tk.Scale(
            tint_box, from_=0, to=50, orient='horizontal', showvalue=False,
            bg=self.c_card, fg='#fb923c', activebackground='#f97316',
            troughcolor='#262634', highlightthickness=0, bd=0, sliderrelief='flat',
            sliderlength=18, width=12, cursor="hand2", command=self.on_tint_change
        )
        self.tint_slider.set(self.warm_tint)
        self.tint_slider.pack(fill='x', pady=(3, 0))

        # Kısayol İpuçları
        self.tip_lbl = tk.Label(
            self.frame_display,
            text=self.t("hotkey_hint").format(mod=self.get_mod_display_name()),
            font=("Segoe UI", 7),
            fg='#666678',
            bg=self.c_surface,
            wraplength=310,
            justify='center'
        )
        self.tip_lbl.pack(pady=(4, 6))

        # Alt Butonlar
        actions = tk.Frame(self.frame_display, bg=self.c_surface)
        actions.pack(fill='x')

        self.btn_rst = FluentButton(actions, text=self.t("btn_reset"), icon_img=self.icon_reset, command=self.reset_all, fg='#c7d2fe')
        self.btn_rst.pack(side='left', fill='x', expand=True, padx=(0, 3))

        self.btn_q = FluentButton(actions, text=self.t("btn_quit"), icon_img=self.icon_power, command=self.quit_app, fg='#fca5a5', hover_bg='#3b1d24')
        self.btn_q.pack(side='right', fill='x', expand=True, padx=(3, 0))

    def build_settings_tab(self):
        self.frame_settings = tk.Frame(self.content_frame, bg=self.c_surface)

        # 1. Başlangıç ve Otomasyon
        box_auto = tk.Frame(self.frame_settings, bg=self.c_card, padx=12, pady=8)
        box_auto.pack(fill='x', pady=(0, 6))

        self.start_var = tk.BooleanVar(value=is_startup_enabled())
        self.chk_st = tk.Checkbutton(
            box_auto, text=self.t("startup"), variable=self.start_var,
            font=("Segoe UI Variable Text", 9), fg=self.c_text_p, bg=self.c_card,
            activebackground=self.c_card, activeforeground=self.c_text_p, selectcolor='#262634',
            cursor="hand2", command=self.toggle_startup
        )
        self.chk_st.pack(anchor='w', pady=(0, 3))

        self.sched_var = tk.BooleanVar(value=self.schedule_enabled)
        self.chk_sc = tk.Checkbutton(
            box_auto, text=self.t("auto_night"), variable=self.sched_var,
            font=("Segoe UI Variable Text", 9), fg=self.c_text_p, bg=self.c_card,
            activebackground=self.c_card, activeforeground=self.c_text_p, selectcolor='#262634',
            cursor="hand2", command=self.toggle_schedule
        )
        self.chk_sc.pack(anchor='w', pady=(0, 3))

        self.bat_var = tk.BooleanVar(value=self.battery_saver_enabled)
        self.chk_bat = tk.Checkbutton(
            box_auto, text=self.t("battery_saver"), variable=self.bat_var,
            font=("Segoe UI Variable Text", 9), fg=self.c_text_p, bg=self.c_card,
            activebackground=self.c_card, activeforeground=self.c_text_p, selectcolor='#262634',
            cursor="hand2", command=self.toggle_battery
        )
        self.chk_bat.pack(anchor='w')

        # 2. Dil ve Kısayol Tercihleri
        box_prefs = tk.Frame(self.frame_settings, bg=self.c_card, padx=12, pady=8)
        box_prefs.pack(fill='x', pady=4)

        lang_row = tk.Frame(box_prefs, bg=self.c_card)
        lang_row.pack(fill='x', pady=(0, 6))

        self.lbl_lang_t = tk.Label(lang_row, text=self.t("lang_title"), font=("Segoe UI Variable Text", 8, "bold"), fg=self.c_text_p, bg=self.c_card)
        self.lbl_lang_t.pack(side='left')

        self.btn_lang_tr = tk.Button(
            lang_row, text="TR", font=("Segoe UI", 8, "bold" if self.lang == "tr" else "normal"),
            bg='#0078d4' if self.lang == "tr" else '#262634', fg='#ffffff', bd=0, padx=8, pady=2,
            cursor="hand2", command=lambda: self.change_language("tr")
        )
        self.btn_lang_tr.pack(side='right', padx=(3, 0))

        self.btn_lang_en = tk.Button(
            lang_row, text="EN", font=("Segoe UI", 8, "bold" if self.lang == "en" else "normal"),
            bg='#0078d4' if self.lang == "en" else '#262634', fg='#ffffff', bd=0, padx=8, pady=2,
            cursor="hand2", command=lambda: self.change_language("en")
        )
        self.btn_lang_en.pack(side='right')

        mod_row = tk.Frame(box_prefs, bg=self.c_card)
        mod_row.pack(fill='x')

        self.lbl_mod_t = tk.Label(mod_row, text=self.t("hotkey_mod_title"), font=("Segoe UI Variable Text", 8), fg=self.c_text_s, bg=self.c_card)
        self.lbl_mod_t.pack(anchor='w', pady=(0, 4))

        mod_btn_box = tk.Frame(mod_row, bg=self.c_card)
        mod_btn_box.pack(fill='x')

        self.btn_m1 = tk.Button(
            mod_btn_box, text="Ctrl+Alt", font=("Segoe UI", 7),
            bg='#0078d4' if self.hotkey_mod == "ctrl_alt" else '#262634', fg='#ffffff', bd=0, padx=6, pady=2,
            cursor="hand2", command=lambda: self.change_hotkey_mod("ctrl_alt")
        )
        self.btn_m1.pack(side='left', fill='x', expand=True, padx=(0, 2))

        self.btn_m2 = tk.Button(
            mod_btn_box, text="Ctrl+Shift", font=("Segoe UI", 7),
            bg='#0078d4' if self.hotkey_mod == "ctrl_shift" else '#262634', fg='#ffffff', bd=0, padx=6, pady=2,
            cursor="hand2", command=lambda: self.change_hotkey_mod("ctrl_shift")
        )
        self.btn_m2.pack(side='left', fill='x', expand=True, padx=(2, 2))

        self.btn_m3 = tk.Button(
            mod_btn_box, text="Alt+Shift", font=("Segoe UI", 7),
            bg='#0078d4' if self.hotkey_mod == "alt_shift" else '#262634', fg='#ffffff', bd=0, padx=6, pady=2,
            cursor="hand2", command=lambda: self.change_hotkey_mod("alt_shift")
        )
        self.btn_m3.pack(side='right', fill='x', expand=True, padx=(2, 0))

        # 3. Güncelleme ve GitHub
        box_update = tk.Frame(self.frame_settings, bg=self.c_card, padx=12, pady=8)
        box_update.pack(fill='x', pady=4)

        u_head = tk.Frame(box_update, bg=self.c_card)
        u_head.pack(fill='x')

        self.u_title_lbl = tk.Label(u_head, text=self.t("version_status"), font=("Segoe UI Variable Text", 9, "bold"), fg='#818cf8', bg=self.c_card)
        self.u_title_lbl.pack(side='left')

        self.update_status_lbl = tk.Label(u_head, text=f"v{APP_VERSION}", font=("Segoe UI", 8), fg='#10b981', bg=self.c_card)
        self.update_status_lbl.pack(side='right')

        self.btn_chk = FluentButton(
            box_update, text=self.t("check_updates"), command=self.check_for_updates,
            bg='#232332', fg='#38bdf8', font_size=8
        )
        self.btn_chk.pack(fill='x', pady=(6, 4))

        btn_gh = FluentButton(
            box_update, text="GitHub Repository", command=lambda: webbrowser.open(f"https://github.com/{GITHUB_REPO}"),
            bg='#232332', fg='#e4e4e7', font_size=8
        )
        btn_gh.pack(fill='x')

    def change_language(self, new_lang):
        self.lang = new_lang
        self.save_config()
        self.refresh_ui_texts()

    def change_hotkey_mod(self, new_mod):
        self.hotkey_mod = new_mod
        self.save_config()
        self.btn_m1.config(bg='#0078d4' if self.hotkey_mod == "ctrl_alt" else '#262634')
        self.btn_m2.config(bg='#0078d4' if self.hotkey_mod == "ctrl_shift" else '#262634')
        self.btn_m3.config(bg='#0078d4' if self.hotkey_mod == "alt_shift" else '#262634')
        self.tip_lbl.config(text=self.t("hotkey_hint").format(mod=self.get_mod_display_name()))

    def refresh_ui_texts(self):
        self.tab_btn_display.config(text=self.t("tab_display"))
        self.tab_btn_settings.config(text=self.t("tab_settings"))
        self.p_cinema.set_text(self.t("p_cinema"))
        self.p_office.set_text(self.t("p_office"))
        self.p_boost.set_text(self.t("p_boost"))
        self.b_title_lbl.config(text=self.t("brightness"))
        self.v_title_lbl.config(text=self.t("volume"))
        self.t_title_lbl.config(text=self.t("night_light"))
        self.tip_lbl.config(text=self.t("hotkey_hint").format(mod=self.get_mod_display_name()))
        self.btn_rst.set_text(self.t("btn_reset"))
        self.btn_q.set_text(self.t("btn_quit"))

        self.chk_st.config(text=self.t("startup"))
        self.chk_sc.config(text=self.t("auto_night"))
        self.chk_bat.config(text=self.t("battery_saver"))
        self.lbl_lang_t.config(text=self.t("lang_title"))
        self.lbl_mod_t.config(text=self.t("hotkey_mod_title"))
        self.u_title_lbl.config(text=self.t("version_status"))
        self.btn_chk.set_text(self.t("check_updates"))
        self.footer_lbl.config(text=self.t("footer").format(ver=APP_VERSION))

        self.btn_lang_tr.config(bg='#0078d4' if self.lang == "tr" else '#262634', font=("Segoe UI", 8, "bold" if self.lang == "tr" else "normal"))
        self.btn_lang_en.config(bg='#0078d4' if self.lang == "en" else '#262634', font=("Segoe UI", 8, "bold" if self.lang == "en" else "normal"))

    def switch_tab(self, tab):
        self.active_tab = tab
        if tab == "display":
            self.frame_settings.pack_forget()
            self.frame_display.pack(fill='both', expand=True)
            self.tab_btn_display.config(bg='#222230', fg='#ffffff', font=("Segoe UI Variable Text", 9, "bold"))
            self.tab_btn_settings.config(bg='#13131a', fg='#8e8e9f', font=("Segoe UI Variable Text", 9))
        else:
            self.frame_display.pack_forget()
            self.frame_settings.pack(fill='both', expand=True)
            self.tab_btn_settings.config(bg='#222230', fg='#ffffff', font=("Segoe UI Variable Text", 9, "bold"))
            self.tab_btn_display.config(bg='#13131a', fg='#8e8e9f', font=("Segoe UI Variable Text", 9))

    def setup_events(self):
        self.root.bind("<FocusOut>", lambda e: self.hide_popup())
        self.root.bind("<Escape>", lambda e: self.hide_popup())
        self.root.bind("<MouseWheel>", self.on_mouse_wheel)

    def on_mouse_wheel(self, event):
        delta = 5 if event.delta > 0 else -5
        new_val = max(20, min(100, self.current_brightness + delta))
        self.slider.set(new_val)
        self.on_slider_change(new_val)

    def on_slider_change(self, val):
        val = int(val)
        self.current_brightness = val
        self.b_val_lbl.config(text=f"%{val}")
        self.update_header_badge()
        apply_gamma(self.current_brightness, self.warm_tint)
        self.save_config()

    def on_volume_change(self, val):
        val = int(val)
        self.current_volume = val
        self.v_val_lbl.config(text=f"%{val}")
        self.update_header_badge()
        self.audio.set_volume(val)

    def on_tint_change(self, val):
        val = int(val)
        self.warm_tint = val
        self.tint_val_lbl.config(text=f"%{val}")
        apply_gamma(self.current_brightness, self.warm_tint)
        self.save_config()

    def update_header_badge(self):
        self.badge_lbl.config(text=f"☀️ %{self.current_brightness}  🔊 %{self.current_volume}")

    def toggle_mute(self):
        is_muted = self.audio.toggle_mute()
        if is_muted:
            self.v_icon_btn.config(image=self.icon_speaker_mute)
            self.osd.show(self.t("osd_mute"), 0, "🔇", "#f87171")
        else:
            self.v_icon_btn.config(image=self.icon_speaker)
            self.osd.show(self.t("osd_volume"), self.current_volume, "🔊", "#0078d4")

    def apply_boost_mode(self):
        """Kısık filmler ve videolar için ses ve parlaklığı maksimum kazanca çeker."""
        self.set_preset(100, 0, 100)
        self.osd.show(self.t("osd_boost"), 100, "⚡", "#38bdf8")

    def set_preset(self, brightness, tint, volume=None):
        self.slider.set(brightness)
        self.tint_slider.set(tint)
        self.current_brightness = brightness
        self.warm_tint = tint
        self.b_val_lbl.config(text=f"%{brightness}")
        self.tint_val_lbl.config(text=f"%{tint}")
        apply_gamma(brightness, tint)

        if volume is not None:
            self.vol_slider.set(volume)
            self.on_volume_change(volume)

        self.save_config()

    def reset_all(self):
        self.set_preset(100, 0, 50)
        self.osd.show(self.t("osd_reset"), 100, "☀️", "#0078d4")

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
                self.root.after(0, lambda: self.update_status_lbl.config(text=self.t("checking"), fg='#38bdf8'))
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
                self.root.after(0, lambda: self.update_status_lbl.config(text=self.t("conn_error"), fg='#8e8e9f'))
        threading.Thread(target=worker, daemon=True).start()

    # --- Dinamik Modifer'lı Hotkey Dinleyici ---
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

        while True:
            time.sleep(0.06)
            if not self.hotkeys_enabled:
                continue

            ctrl_pressed = (user32.GetAsyncKeyState(VK_CONTROL) & 0x8000) != 0
            alt_pressed = (user32.GetAsyncKeyState(VK_MENU) & 0x8000) != 0
            shift_pressed = (user32.GetAsyncKeyState(VK_SHIFT) & 0x8000) != 0

            mod_match = False
            if self.hotkey_mod == "ctrl_alt":
                mod_match = ctrl_pressed and alt_pressed
            elif self.hotkey_mod == "ctrl_shift":
                mod_match = ctrl_pressed and shift_pressed
            elif self.hotkey_mod == "alt_shift":
                mod_match = alt_pressed and shift_pressed

            if mod_match:
                # 1. Parlaklık Artır / Azalt (Yukarı / Aşağı)
                if (user32.GetAsyncKeyState(VK_UP) & 0x8000) != 0:
                    new_val = min(100, self.current_brightness + 5)
                    self.root.after(0, lambda v=new_val: self.apply_hotkey_brightness(v))
                    time.sleep(0.20)
                elif (user32.GetAsyncKeyState(VK_DOWN) & 0x8000) != 0:
                    new_val = max(20, self.current_brightness - 5)
                    self.root.after(0, lambda v=new_val: self.apply_hotkey_brightness(v))
                    time.sleep(0.20)

                # 2. Ses Artır / Azalt (Sağ / Sol)
                elif (user32.GetAsyncKeyState(VK_RIGHT) & 0x8000) != 0:
                    new_vol = min(100, self.current_volume + 5)
                    self.root.after(0, lambda v=new_vol: self.apply_hotkey_volume(v))
                    time.sleep(0.18)
                elif (user32.GetAsyncKeyState(VK_LEFT) & 0x8000) != 0:
                    new_vol = max(0, self.current_volume - 5)
                    self.root.after(0, lambda v=new_vol: self.apply_hotkey_volume(v))
                    time.sleep(0.18)

                # 3. Ses Boost (B Tuşu)
                elif (user32.GetAsyncKeyState(VK_B) & 0x8000) != 0:
                    self.root.after(0, self.apply_boost_mode)
                    time.sleep(0.35)

                # 4. Sesi Kapat / Aç (M Tuşu)
                elif (user32.GetAsyncKeyState(VK_M) & 0x8000) != 0:
                    self.root.after(0, self.toggle_mute)
                    time.sleep(0.35)

                # 5. Gece Işığı (N Tuşu)
                elif (user32.GetAsyncKeyState(VK_N) & 0x8000) != 0:
                    new_tint = 30 if self.warm_tint == 0 else 0
                    self.root.after(0, lambda t=new_tint: self.apply_hotkey_tint(t))
                    time.sleep(0.35)

    def apply_hotkey_brightness(self, new_val):
        self.slider.set(new_val)
        self.on_slider_change(new_val)
        self.osd.show(self.t("osd_brightness"), new_val, "☀️", "#0078d4")

    def apply_hotkey_volume(self, new_vol):
        self.vol_slider.set(new_vol)
        self.on_volume_change(new_vol)
        self.osd.show(self.t("osd_volume"), new_vol, "🔊", "#00a4ef")

    def apply_hotkey_tint(self, new_tint):
        self.tint_slider.set(new_tint)
        self.on_tint_change(new_tint)
        txt = self.t("osd_night_on") if new_tint > 0 else self.t("osd_night_off")
        self.osd.show(txt, new_tint * 2 if new_tint > 0 else 100, "🌙", "#f97316")

    # --- Pil ve Zamanlayıcı Arka Plan Servisi ---
    def background_checks(self):
        try:
            if self.battery_saver_enabled:
                ac_status, _ = get_battery_status()
                if ac_status == 0 and self.last_battery_state == 1:
                    if self.current_brightness > 55:
                        self.set_preset(50, self.warm_tint)
                        self.osd.show(self.t("osd_battery"), 50, "🔋", "#10b981")
                self.last_battery_state = ac_status

            if self.schedule_enabled:
                cur_hour = time.localtime().tm_hour
                if cur_hour >= 20 or cur_hour < 8:
                    if self.warm_tint == 0 and self.current_brightness > 50:
                        self.set_preset(40, 25)
                        self.osd.show(self.t("osd_auto_night"), 40, "🌙", "#fb923c")
                elif cur_hour == 8 and time.localtime().tm_min < 2:
                    if self.warm_tint > 0 or self.current_brightness < 80:
                        self.set_preset(100, 0)
                        self.osd.show(self.t("osd_auto_day"), 100, "☀️", "#0078d4")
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
        menu = pystray.Menu(
            pystray.MenuItem(self.t("tray_open"), lambda: self.root.after(0, self.toggle_popup), default=True),
            pystray.MenuItem("Film & Boost ⚡", lambda: self.root.after(0, self.apply_boost_mode)),
            pystray.MenuItem("Sinema / Gece 🌙", lambda: self.root.after(0, lambda: self.set_preset(30, 25, 75))),
            pystray.MenuItem(self.t("btn_reset"), lambda: self.root.after(0, self.reset_all)),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(self.t("btn_quit"), lambda: self.root.after(0, self.quit_app))
        )
        self.tray_icon = pystray.Icon(
            APP_NAME,
            self.tray_image,
            f"{APP_NAME} - Ekran & Ses Merkezi",
            menu=menu
        )
        threading.Thread(target=self.tray_icon.run, daemon=True).start()

    def quit_app(self):
        restore_brightness()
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
        restore_brightness()

if __name__ == '__main__':
    main()
