import sys
import os
import threading
import gc
import ctypes
from ctypes import wintypes
import tkinter as tk
from PIL import Image, ImageDraw, ImageTk
import pystray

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

# Bellek Tahsisatını (Allocation) Sıfırlamak İçin Sabit Ramp Belleği
_reusable_ramp = RAMP()
original_ramp = RAMP()
has_original_ramp = False

# Uygulama açılışında mevcut gama ayarını güvenli şekilde yedekle
hdc_init = user32.GetDC(0)
if hdc_init:
    try:
        if gdi32.GetDeviceGammaRamp(hdc_init, ctypes.byref(original_ramp)):
            has_original_ramp = True
    finally:
        user32.ReleaseDC(0, hdc_init)

def trim_memory():
    """
    C++ Seviyesinde RAM Optimizasyonu:
    Python Garbage Collector'ı çalıştırır ve Windows çekirdeğine 
    kullanılmayan tüm çalışma belleğini (Working Set) RAM'den boşaltmasını emreder.
    Arka planda RAM kullanımını ~2-5 MB bandına çeker.
    """
    try:
        gc.collect()
        current_process = kernel32.GetCurrentProcess()
        psapi.EmptyWorkingSet(current_process)
    except Exception:
        pass

def set_brightness(percent):
    """Sıfır bellek tahsisatı ile donanımsal gama kontrolü."""
    factor = max(0.20, min(1.0, percent / 100.0))
    for i in range(256):
        val = int(i * 256 * factor)
        if val > 65535:
            val = 65535
        _reusable_ramp.Red[i] = val
        _reusable_ramp.Green[i] = val
        _reusable_ramp.Blue[i] = val

    hdc = user32.GetDC(0)
    if hdc:
        try:
            gdi32.SetDeviceGammaRamp(hdc, ctypes.byref(_reusable_ramp))
        finally:
            user32.ReleaseDC(0, hdc)

def restore_brightness():
    """Orijinal gama ayarını sızıntısız şekilde geri yükler."""
    hdc = user32.GetDC(0)
    if hdc:
        try:
            if has_original_ramp:
                gdi32.SetDeviceGammaRamp(hdc, ctypes.byref(original_ramp))
            else:
                set_brightness(100)
        finally:
            user32.ReleaseDC(0, hdc)

def get_work_area():
    rect = RECT()
    user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(rect), 0)  # SPI_GETWORKAREA
    return rect.left, rect.top, rect.right, rect.bottom


# --- Vektörel İkon Oluşturucu ---
def draw_vector_icon(icon_type, size=20, color="#ffffff"):
    scale = 4
    canvas_size = size * scale
    img = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cx = canvas_size / 2
    cy = canvas_size / 2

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

    elif icon_type == "reset":
        bbox = (cx - 13*scale, cy - 13*scale, cx + 13*scale, cy + 13*scale)
        draw.arc(bbox, start=45, end=320, fill=color, width=int(2.4 * scale))
        tip_x = cx + 8 * scale
        tip_y = cy - 10 * scale
        points = [
            (tip_x, tip_y - 6 * scale),
            (tip_x + 7 * scale, tip_y),
            (tip_x, tip_y + 6 * scale)
        ]
        draw.polygon(points, fill=color)

    elif icon_type == "power":
        r = 12 * scale
        bbox = (cx - r, cy - r + 3*scale, cx + r, cy + r + 3*scale)
        draw.arc(bbox, start=135, end=405, fill=color, width=int(2.4 * scale))
        draw.line((cx, cy - 12 * scale, cx, cy - 1 * scale), fill=color, width=int(2.4 * scale))

    elif icon_type == "sun_dim":
        r = 6 * scale
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=color, width=int(2 * scale))

    elif icon_type == "sun_bright":
        r = 8 * scale
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color)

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


# --- Fluent Buton ---
class FluentButton(tk.Frame):
    def __init__(self, parent, text, icon_img=None, command=None, bg='#23232e', hover_bg='#2f2f3d',
                 active_bg='#3b3b4f', fg='#e4e4e7', hover_fg='#ffffff', border_color='#323242', **kwargs):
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
            self.icon_label.pack(side='left', padx=(10, 4), pady=7)

        self.text_label = tk.Label(
            self.inner,
            text=text,
            font=("Segoe UI Variable Text", 9, "bold" if "Sıfırla" in text else "normal"),
            fg=self.fg_color,
            bg=self.bg_color,
            cursor="hand2"
        )
        self.text_label.pack(side='left', padx=(6 if not icon_img else 2, 12), pady=7)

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


class BrightnessApp:
    def __init__(self, root):
        self.root = root
        self.is_visible = False
        self.current_brightness = 100

        # Windows 11 Fluent Renkleri
        self.c_bg = '#141419'
        self.c_surface = '#1e1e26'
        self.c_border = '#2a2a38'
        self.c_text_p = '#f4f4f8'

        self.root.overrideredirect(True)
        self.root.attributes('-topmost', True)
        self.root.configure(bg=self.c_bg)

        ico_path = get_resource_path("app_icon.ico")
        if os.path.exists(ico_path):
            try:
                self.root.iconbitmap(ico_path)
            except Exception:
                pass

        self.width = 310
        self.height = 250

        self.load_vector_icons()
        self.setup_ui()
        self.setup_events()

        self.root.withdraw()

        # Sistem Tepsisi
        self.tray_image = create_tray_icon()
        self.setup_tray()

        # Başlangıçta gereksiz belleği temizle
        self.root.after(500, trim_memory)

    def load_vector_icons(self):
        self.icon_title = ImageTk.PhotoImage(draw_vector_icon("sun", size=22, color="#38bdf8"))
        self.icon_reset = ImageTk.PhotoImage(draw_vector_icon("reset", size=14, color="#a5b4fc"))
        self.icon_power = ImageTk.PhotoImage(draw_vector_icon("power", size=14, color="#f87171"))
        self.icon_dim = ImageTk.PhotoImage(draw_vector_icon("sun_dim", size=14, color="#717184"))
        self.icon_bright = ImageTk.PhotoImage(draw_vector_icon("sun_bright", size=16, color="#fbbf24"))

    def setup_ui(self):
        self.outer_border = tk.Frame(self.root, bg=self.c_border, padx=1, pady=1)
        self.outer_border.pack(fill='both', expand=True)

        self.card = tk.Frame(self.outer_border, bg=self.c_surface)
        self.card.pack(fill='both', expand=True, padx=1, pady=1)

        # Başlık ve Yüzde Rozeti
        header_frame = tk.Frame(self.card, bg=self.c_surface)
        header_frame.pack(fill='x', padx=18, pady=(16, 12))

        title_icon_lbl = tk.Label(header_frame, image=self.icon_title, bg=self.c_surface)
        title_icon_lbl.pack(side='left', padx=(0, 8))

        title_text = tk.Label(
            header_frame,
            text="Ekran Parlaklığı",
            font=("Segoe UI Variable Display", 11, "bold"),
            fg=self.c_text_p,
            bg=self.c_surface
        )
        title_text.pack(side='left')

        self.badge_frame = tk.Frame(header_frame, bg='#282744', padx=8, pady=2)
        self.badge_frame.pack(side='right')

        self.badge_label = tk.Label(
            self.badge_frame,
            text=f"%{self.current_brightness}",
            font=("Segoe UI Variable Text", 10, "bold"),
            fg='#818cf8',
            bg='#282744'
        )
        self.badge_label.pack()

        # Kaydırıcı (Slider)
        slider_box = tk.Frame(self.card, bg='#181820', padx=12, pady=10)
        slider_box.pack(fill='x', padx=16, pady=4)

        slider_row = tk.Frame(slider_box, bg='#181820')
        slider_row.pack(fill='x')

        dim_lbl = tk.Label(slider_row, image=self.icon_dim, bg='#181820')
        dim_lbl.pack(side='left', padx=(0, 6))

        self.slider = tk.Scale(
            slider_row,
            from_=20,
            to=100,
            orient='horizontal',
            showvalue=False,
            bg='#181820',
            fg=self.c_text_p,
            activebackground='#818cf8',
            troughcolor='#262636',
            highlightthickness=0,
            bd=0,
            sliderrelief='flat',
            sliderlength=20,
            width=14,
            cursor="hand2",
            command=self.on_slider_change
        )
        self.slider.set(self.current_brightness)
        self.slider.pack(side='left', fill='x', expand=True)

        bright_lbl = tk.Label(slider_row, image=self.icon_bright, bg='#181820')
        bright_lbl.pack(side='right', padx=(6, 0))

        # Butonlar
        buttons_frame = tk.Frame(self.card, bg=self.c_surface)
        buttons_frame.pack(fill='x', padx=16, pady=(14, 10))

        self.btn_reset = FluentButton(
            buttons_frame,
            text="Sıfırla (%100)",
            icon_img=self.icon_reset,
            command=self.reset_brightness,
            bg='#232332',
            hover_bg='#2e2e42',
            active_bg='#3c3b58',
            fg='#c7d2fe',
            hover_fg='#ffffff',
            border_color='#34344a'
        )
        self.btn_reset.pack(side='left', fill='x', expand=True, padx=(0, 5))

        self.btn_quit = FluentButton(
            buttons_frame,
            text="Çıkış",
            icon_img=self.icon_power,
            command=self.quit_app,
            bg='#232332',
            hover_bg='#3b2024',
            active_bg='#4c242a',
            fg='#fca5a5',
            hover_fg='#ffffff',
            border_color='#34344a'
        )
        self.btn_quit.pack(side='right', fill='x', expand=True, padx=(5, 0))

        # Alt Bilgi
        footer_label = tk.Label(
            self.card,
            text="Win32 GDI32 Gama Çıkışı • C++ Düzeyi Bellek Yönetimi",
            font=("Segoe UI", 7),
            fg='#666678',
            bg=self.c_surface
        )
        footer_label.pack(side='bottom', pady=(0, 10))

    def setup_events(self):
        self.root.bind("<FocusOut>", self.on_focus_out)
        self.root.bind("<Escape>", lambda e: self.hide_popup())
        self.root.bind("<MouseWheel>", self.on_mouse_wheel)

    def on_mouse_wheel(self, event):
        delta = 5 if event.delta > 0 else -5
        new_val = max(20, min(100, self.current_brightness + delta))
        self.slider.set(new_val)
        self.on_slider_change(new_val)

    def on_focus_out(self, event=None):
        self.hide_popup()

    def on_slider_change(self, val):
        val = int(val)
        # CPU tasarrufu: Değer aynıysa Win32 API'yi gereksiz çağırma
        if val == self.current_brightness and hasattr(self, '_init_done'):
            return
        self._init_done = True
        self.current_brightness = val
        self.badge_label.config(text=f"%{val}")
        set_brightness(val)

    def reset_brightness(self):
        self.slider.set(100)
        self.on_slider_change(100)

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
            # Pencere gizlendiğinde RAM'i derhal minimuma çek
            self.root.after(100, trim_memory)

    def toggle_popup(self):
        if self.is_visible:
            self.hide_popup()
        else:
            self.show_popup()

    def setup_tray(self):
        menu = pystray.Menu(
            pystray.MenuItem("Parlaklık Ayarla", lambda: self.root.after(0, self.toggle_popup), default=True),
            pystray.MenuItem("Sıfırla (%100)", lambda: self.root.after(0, self.reset_brightness)),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Çıkış", lambda: self.root.after(0, self.quit_app))
        )
        self.tray_icon = pystray.Icon(
            "BrightnessApp",
            self.tray_image,
            "Ekran Parlaklığı",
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
    app = BrightnessApp(root)
    try:
        root.mainloop()
    finally:
        restore_brightness()

if __name__ == '__main__':
    main()
