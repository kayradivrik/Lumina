import sys
import os
import threading
import gc
import winreg
import webbrowser
import ctypes
from ctypes import wintypes
import tkinter as tk
from PIL import Image, ImageDraw, ImageTk
import pystray

APP_NAME = "Lumina"
APP_VERSION = "2.0.0"
APP_AUTHOR = "Kayra"
GITHUB_URL = "https://github.com"
REG_RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"

def get_resource_path(relative_path):
    """PyInstaller tek dosya ve yerel çalışma dizinini destekleyen kaynak bulucu."""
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

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
kernel32 = ctypes.windll.kernel32
psapi = ctypes.windll.psapi

_reusable_ramp = RAMP()
original_ramp = RAMP()
has_original_ramp = False

# Uygulama açılışında orijinal gama ayarını yedekle
hdc_init = user32.GetDC(0)
if hdc_init:
    try:
        if gdi32.GetDeviceGammaRamp(hdc_init, ctypes.byref(original_ramp)):
            has_original_ramp = True
    finally:
        user32.ReleaseDC(0, hdc_init)

def trim_memory():
    """Çalışma kümesini (Working Set) RAM'den boşaltarak C++ seviyesi bellek sağlar."""
    try:
        gc.collect()
        current_process = kernel32.GetCurrentProcess()
        psapi.EmptyWorkingSet(current_process)
    except Exception:
        pass

def apply_gamma(brightness_percent, warm_tint_percent=0):
    """
    Donanımsal parlaklık ve mavi ışık filtresini uygular.
    brightness_percent: 20 - 100
    warm_tint_percent: 0 - 50 (Mavi kanalını kısarak sıcak gece tonu verir)
    """
    b_factor = max(0.20, min(1.0, brightness_percent / 100.0))
    warm_factor = max(0.0, min(0.50, warm_tint_percent / 100.0))

    # Kırmızı ve yeşil parlaklıkla ölçeklenir, mavi ise sıcak ton faktörüyle yumuşatılır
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
    """Orijinal ekran gama profilini geri yükler."""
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
    user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(rect), 0)  # SPI_GETWORKAREA
    return rect.left, rect.top, rect.right, rect.bottom

# --- Windows Başlangıç Kayıt Defteri Kontrolü ---
def is_startup_enabled():
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_RUN_KEY, 0, winreg.KEY_READ)
        winreg.QueryValueEx(key, APP_NAME)
        winreg.CloseKey(key)
        return True
    except FileNotFoundError:
        return False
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
    except Exception as e:
        print("Startup error:", e)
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

    elif icon_type == "moon":
        # Hilal Gece İkonu
        r = 12 * scale
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color)
        draw.ellipse((cx - r * 0.4, cy - r * 1.1, cx + r * 1.4, cy + r * 0.7), fill=(0, 0, 0, 0))

    elif icon_type == "gear":
        # Ayarlar Dişli İkonu
        draw.ellipse((cx - 10*scale, cy - 10*scale, cx + 10*scale, cy + 10*scale), outline=color, width=int(3*scale))
        draw.ellipse((cx - 4*scale, cy - 4*scale, cx + 4*scale, cy + 4*scale), fill=color)

    elif icon_type == "display":
        # Monitör İkonu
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
    return draw_vector_icon("sun", size=64, color="#f59e0b")


# --- Fluent Modern Buton ---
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


# --- Ana Lumina Uygulaması ---
class LuminaApp:
    def __init__(self, root):
        self.root = root
        self.is_visible = False
        self.current_brightness = 100
        self.warm_tint = 0
        self.active_tab = "display"

        # Tema Renkleri
        self.c_bg = '#0e0e12'
        self.c_surface = '#181820'
        self.c_border = '#262634'
        self.c_card = '#1c1c26'
        self.c_accent = '#6366f1'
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

        self.width = 330
        self.height = 360

        self.load_icons()
        self.setup_ui()
        self.setup_events()

        self.root.withdraw()
        self.tray_image = create_tray_icon()
        self.setup_tray()

        self.root.after(400, trim_memory)

    def load_icons(self):
        self.icon_display_tab = ImageTk.PhotoImage(draw_vector_icon("display", size=15, color="#818cf8"))
        self.icon_settings_tab = ImageTk.PhotoImage(draw_vector_icon("gear", size=15, color="#818cf8"))
        self.icon_sun = ImageTk.PhotoImage(draw_vector_icon("sun", size=16, color="#fbbf24"))
        self.icon_moon = ImageTk.PhotoImage(draw_vector_icon("moon", size=15, color="#fb923c"))
        self.icon_reset = ImageTk.PhotoImage(draw_vector_icon("reset", size=14, color="#a5b4fc"))
        self.icon_power = ImageTk.PhotoImage(draw_vector_icon("power", size=14, color="#f87171"))

        # Başlık Logosu (512x512 logo.png varsa onu yükle)
        logo_path = get_resource_path("logo.png")
        if os.path.exists(logo_path):
            try:
                im = Image.open(logo_path).resize((24, 24), Image.Resampling.LANCZOS)
                self.logo_header = ImageTk.PhotoImage(im)
            except Exception:
                self.logo_header = ImageTk.PhotoImage(draw_vector_icon("sun", size=22, color="#38bdf8"))
        else:
            self.logo_header = ImageTk.PhotoImage(draw_vector_icon("sun", size=22, color="#38bdf8"))

    def setup_ui(self):
        self.outer_border = tk.Frame(self.root, bg=self.c_border, padx=1, pady=1)
        self.outer_border.pack(fill='both', expand=True)

        self.card = tk.Frame(self.outer_border, bg=self.c_surface)
        self.card.pack(fill='both', expand=True, padx=1, pady=1)

        # 1. Üst Başlık Çubuğu
        header = tk.Frame(self.card, bg=self.c_surface)
        header.pack(fill='x', padx=16, pady=(14, 10))

        logo_lbl = tk.Label(header, image=self.logo_header, bg=self.c_surface)
        logo_lbl.pack(side='left', padx=(0, 8))

        title_lbl = tk.Label(
            header,
            text=APP_NAME,
            font=("Segoe UI Variable Display", 12, "bold"),
            fg=self.c_text_p,
            bg=self.c_surface
        )
        title_lbl.pack(side='left')

        badge_container = tk.Frame(header, bg='#242436', padx=7, pady=2)
        badge_container.pack(side='right')

        self.badge_lbl = tk.Label(
            badge_container,
            text=f"%{self.current_brightness}",
            font=("Segoe UI Variable Text", 10, "bold"),
            fg='#818cf8',
            bg='#242436'
        )
        self.badge_lbl.pack()

        # 2. Modern Sekme Çubuğu (Tabs: Ekran | Ayarlar)
        tab_bar = tk.Frame(self.card, bg='#13131a', padx=2, pady=2)
        tab_bar.pack(fill='x', padx=16, pady=(0, 10))

        self.tab_btn_display = tk.Button(
            tab_bar,
            text=" Ekran",
            image=self.icon_display_tab,
            compound='left',
            font=("Segoe UI Variable Text", 9, "bold"),
            fg='#ffffff',
            bg='#222230',
            activebackground='#2a2a3c',
            activeforeground='#ffffff',
            bd=0,
            cursor="hand2",
            pady=5,
            command=lambda: self.switch_tab("display")
        )
        self.tab_btn_display.pack(side='left', fill='x', expand=True, padx=(0, 2))

        self.tab_btn_settings = tk.Button(
            tab_bar,
            text=" Ayarlar",
            image=self.icon_settings_tab,
            compound='left',
            font=("Segoe UI Variable Text", 9),
            fg='#8e8e9f',
            bg='#13131a',
            activebackground='#222230',
            activeforeground='#ffffff',
            bd=0,
            cursor="hand2",
            pady=5,
            command=lambda: self.switch_tab("settings")
        )
        self.tab_btn_settings.pack(side='right', fill='x', expand=True, padx=(2, 0))

        # 3. Sekme İçerikleri Kapsayıcısı
        self.content_frame = tk.Frame(self.card, bg=self.c_surface)
        self.content_frame.pack(fill='both', expand=True, padx=16)

        self.build_display_tab()
        self.build_settings_tab()
        self.switch_tab("display")

        # 4. Alt Bilgi
        footer = tk.Label(
            self.card,
            text=f"{APP_NAME} v{APP_VERSION} • Win32 GDI32 Donanım Çıkışı",
            font=("Segoe UI", 7),
            fg='#606072',
            bg=self.c_surface
        )
        footer.pack(side='bottom', pady=(0, 8))

    def build_display_tab(self):
        self.frame_display = tk.Frame(self.content_frame, bg=self.c_surface)

        # Hızlı Ön Ayarlar (Quick Presets)
        presets_box = tk.Frame(self.frame_display, bg=self.c_surface)
        presets_box.pack(fill='x', pady=(0, 8))

        p30 = FluentButton(presets_box, text="Gece (%30)", command=lambda: self.set_preset(30, 25), font_size=8)
        p30.pack(side='left', fill='x', expand=True, padx=(0, 3))

        p60 = FluentButton(presets_box, text="Ofis (%60)", command=lambda: self.set_preset(60, 10), font_size=8)
        p60.pack(side='left', fill='x', expand=True, padx=(2, 2))

        p100 = FluentButton(presets_box, text="Canlı (%100)", command=lambda: self.set_preset(100, 0), font_size=8, bold=True)
        p100.pack(side='right', fill='x', expand=True, padx=(3, 0))

        # Parlaklık Kaydırıcı Kartı
        b_box = tk.Frame(self.frame_display, bg=self.c_card, padx=10, pady=8)
        b_box.pack(fill='x', pady=4)

        b_head = tk.Frame(b_box, bg=self.c_card)
        b_head.pack(fill='x')

        b_title = tk.Label(b_head, text="Ekran Parlaklığı", font=("Segoe UI Variable Text", 9, "bold"), fg=self.c_text_p, bg=self.c_card)
        b_title.pack(side='left')

        self.slider = tk.Scale(
            b_box,
            from_=20,
            to=100,
            orient='horizontal',
            showvalue=False,
            bg=self.c_card,
            fg=self.c_text_p,
            activebackground='#818cf8',
            troughcolor='#262634',
            highlightthickness=0,
            bd=0,
            sliderrelief='flat',
            sliderlength=20,
            width=13,
            cursor="hand2",
            command=self.on_slider_change
        )
        self.slider.set(self.current_brightness)
        self.slider.pack(fill='x', pady=(4, 0))

        # Gece Işığı / Sıcak Ton Kartı
        tint_box = tk.Frame(self.frame_display, bg=self.c_card, padx=10, pady=8)
        tint_box.pack(fill='x', pady=6)

        t_head = tk.Frame(tint_box, bg=self.c_card)
        t_head.pack(fill='x')

        t_icon = tk.Label(t_head, image=self.icon_moon, bg=self.c_card)
        t_icon.pack(side='left', padx=(0, 6))

        t_title = tk.Label(t_head, text="Gece Işığı (Mavi Işık Filtresi)", font=("Segoe UI Variable Text", 9), fg=self.c_text_p, bg=self.c_card)
        t_title.pack(side='left')

        self.tint_val_lbl = tk.Label(t_head, text=f"%{self.warm_tint}", font=("Segoe UI Variable Text", 8, "bold"), fg='#fb923c', bg=self.c_card)
        self.tint_val_lbl.pack(side='right')

        self.tint_slider = tk.Scale(
            tint_box,
            from_=0,
            to=50,
            orient='horizontal',
            showvalue=False,
            bg=self.c_card,
            fg='#fb923c',
            activebackground='#f97316',
            troughcolor='#262634',
            highlightthickness=0,
            bd=0,
            sliderrelief='flat',
            sliderlength=18,
            width=12,
            cursor="hand2",
            command=self.on_tint_change
        )
        self.tint_slider.set(self.warm_tint)
        self.tint_slider.pack(fill='x', pady=(4, 0))

        # Hızlı Butonlar (Sıfırla ve Çıkış)
        actions = tk.Frame(self.frame_display, bg=self.c_surface)
        actions.pack(fill='x', pady=(8, 0))

        btn_rst = FluentButton(actions, text="Varsayılan (%100)", icon_img=self.icon_reset, command=self.reset_all, fg='#c7d2fe')
        btn_rst.pack(side='left', fill='x', expand=True, padx=(0, 4))

        btn_q = FluentButton(actions, text="Çıkış", icon_img=self.icon_power, command=self.quit_app, fg='#fca5a5', hover_bg='#3b1d24')
        btn_q.pack(side='right', fill='x', expand=True, padx=(4, 0))

    def build_settings_tab(self):
        self.frame_settings = tk.Frame(self.content_frame, bg=self.c_surface)

        # 1. Başlangıçta Çalıştırma Seçeneği
        st_box = tk.Frame(self.frame_settings, bg=self.c_card, padx=12, pady=10)
        st_box.pack(fill='x', pady=(0, 8))

        self.start_var = tk.BooleanVar(value=is_startup_enabled())
        chk = tk.Checkbutton(
            st_box,
            text="Windows ile Otomatik Başlat",
            variable=self.start_var,
            font=("Segoe UI Variable Text", 9, "bold"),
            fg=self.c_text_p,
            bg=self.c_card,
            activebackground=self.c_card,
            activeforeground=self.c_text_p,
            selectcolor='#262634',
            cursor="hand2",
            command=self.toggle_startup
        )
        chk.pack(anchor='w')

        hint_st = tk.Label(
            st_box,
            text="Sistem tepsisinde sessizce arka planda çalışır.",
            font=("Segoe UI", 7),
            fg=self.c_text_s,
            bg=self.c_card
        )
        hint_st.pack(anchor='w', padx=(24, 0))

        # 2. Hakkında ve Bilgi Kutusu
        about_box = tk.Frame(self.frame_settings, bg=self.c_card, padx=12, pady=10)
        about_box.pack(fill='x', pady=4)

        ab_title = tk.Label(
            about_box,
            text=f"{APP_NAME} Production Edition",
            font=("Segoe UI Variable Text", 9, "bold"),
            fg='#818cf8',
            bg=self.c_card
        )
        ab_title.pack(anchor='w')

        ab_desc = tk.Label(
            about_box,
            text="DDC/CI ve Overlay gerektirmeyen, doğrudan gdi32.dll Win32 gama tabanlı hafif ekran parlaklığı yöneticisi.",
            font=("Segoe UI", 8),
            fg=self.c_text_s,
            bg=self.c_card,
            wraplength=270,
            justify='left'
        )
        ab_desc.pack(anchor='w', pady=(3, 8))

        btn_gh = FluentButton(
            about_box,
            text="GitHub Repository",
            command=lambda: webbrowser.open(GITHUB_URL),
            bg='#232332',
            fg='#38bdf8'
        )
        btn_gh.pack(fill='x')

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
        self.badge_lbl.config(text=f"%{val}")
        apply_gamma(self.current_brightness, self.warm_tint)

    def on_tint_change(self, val):
        val = int(val)
        self.warm_tint = val
        self.tint_val_lbl.config(text=f"%{val}")
        apply_gamma(self.current_brightness, self.warm_tint)

    def set_preset(self, brightness, tint):
        self.slider.set(brightness)
        self.tint_slider.set(tint)
        self.current_brightness = brightness
        self.warm_tint = tint
        self.badge_lbl.config(text=f"%{brightness}")
        self.tint_val_lbl.config(text=f"%{tint}")
        apply_gamma(brightness, tint)

    def reset_all(self):
        self.set_preset(100, 0)

    def toggle_startup(self):
        enabled = self.start_var.get()
        set_startup(enabled)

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
            pystray.MenuItem(f"{APP_NAME} Aç / Gizle", lambda: self.root.after(0, self.toggle_popup), default=True),
            pystray.MenuItem("Varsayılan (%100)", lambda: self.root.after(0, self.reset_all)),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Çıkış", lambda: self.root.after(0, self.quit_app))
        )
        self.tray_icon = pystray.Icon(
            APP_NAME,
            self.tray_image,
            f"{APP_NAME} - Parlaklık & Gece Işığı",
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
    try:
        root.mainloop()
    finally:
        restore_brightness()

if __name__ == '__main__':
    main()
